// Script principal del servidor Hardcore 4 Bosses (Bedrock Script API v2.1.0 estable).
// - Early-execution compliant (no accede a world en scope raíz).
// - 100% compatible con Logros (sin Beta APIs, cheatsRequired: false).
// - 100% mecánicas Vanilla (solo lectura de progreso + Panel superpuesto visual).
// - Progreso 100% sincronizado entre todos los jugadores conectados.
// - Auto-reset Hardcore: si muere un jugador, emite [HC_RESET_TRIGGER] al watchdog.
// - Control SIN chat ni objetos: 2x Agacharse (doble Shift rápido) cicla:
//     compact -> expanded -> hidden -> compact.

import {
  ButtonState,
  CommandPermissionLevel,
  CustomCommandParamType,
  CustomCommandStatus,
  EntityTypes,
  EquipmentSlot,
  InputButton,
  ItemTypes,
  Player,
  system,
  world
} from "@minecraft/server";
import {
  TOTAL_OBJECTIVES,
  checkEntityKillForStep,
  collectAuditableTargets,
  evaluateObjectiveProgress,
  getCurrentObjective,
  getPhaseById
} from "./objectives.js";
import {
  HUD_MODES,
  HUD_TITLE_PREFIX,
  detectDoubleSneak,
  formatDeathResetPayload,
  formatHudTitleCommand,
  getNextHudMode
} from "./hudFormatter.js";

const PROP_STEP_INDEX = "hc_step_index";
const PROP_HUD_MODE = "hc_hud_mode";

const EQUIPMENT_SLOTS = [
  EquipmentSlot.Head,
  EquipmentSlot.Chest,
  EquipmentSlot.Legs,
  EquipmentSlot.Feet,
  EquipmentSlot.Offhand
];

const lastPayloadByPlayer = new Map();
const sneakStateByPlayer = new Map();

let hudRefreshCounter = 0;
let celebrationTicksLeft = 0;
let celebrationText = "";
let resetTriggered = false;

function getCurrentDayNumber() {
  try {
    return Math.max(1, (world.getDay() || 0) + 1);
  } catch {
    return 1;
  }
}

function getStepIndex() {
  const value = world.getDynamicProperty(PROP_STEP_INDEX);
  if (typeof value !== "number" || Number.isNaN(value) || value < 0) {
    return 0;
  }
  return Math.floor(value);
}

function setStepIndex(nextIndex) {
  const clamped = Math.max(0, Math.min(TOTAL_OBJECTIVES, Math.floor(nextIndex)));
  world.setDynamicProperty(PROP_STEP_INDEX, clamped);
}

function getPlayerHudMode(player) {
  const mode = player.getDynamicProperty(PROP_HUD_MODE);
  if (HUD_MODES.includes(mode)) {
    return mode;
  }
  if (mode === "off") return "hidden";
  if (mode === "panel" || mode === "actionbar") return "compact";
  return "compact";
}

function setPlayerHudMode(player, mode) {
  if (HUD_MODES.includes(mode)) {
    player.setDynamicProperty(PROP_HUD_MODE, mode);
  }
}

function collectPlayersSnapshot() {
  const snapshot = [];
  for (const player of world.getAllPlayers()) {
    const items = {};
    try {
      const invComp = player.getComponent("minecraft:inventory");
      const container = invComp?.container;
      if (container) {
        for (let i = 0; i < container.size; i++) {
          const stack = container.getItem(i);
          if (stack && stack.typeId) {
            items[stack.typeId] = (items[stack.typeId] || 0) + stack.amount;
          }
        }
      }
      const equipComp = player.getComponent("minecraft:equippable");
      if (equipComp) {
        for (const slot of EQUIPMENT_SLOTS) {
          const eq = equipComp.getEquipment(slot);
          if (eq && eq.typeId) {
            items[eq.typeId] = (items[eq.typeId] || 0) + eq.amount;
          }
        }
      }
    } catch {
      // Ignorar si el jugador aún está cargando inventario
    }

    snapshot.push({
      name: player.name,
      dimensionId: player.dimension?.id || "minecraft:overworld",
      y: player.location?.y ?? 64,
      items
    });
  }
  return snapshot;
}

function pushHudToPlayer(player, stepIndex, progressInfo, force = false) {
  if (resetTriggered) {
    return;
  }
  const mode = getPlayerHudMode(player);
  const dayNumber = getCurrentDayNumber();
  const payload = formatHudTitleCommand(
    stepIndex,
    progressInfo,
    celebrationText,
    mode,
    dayNumber
  );
  const prev = lastPayloadByPlayer.get(player.id);

  if (!force && prev === payload) {
    return;
  }

  lastPayloadByPlayer.set(player.id, payload);
  player.onScreenDisplay.setTitle(payload, {
    stayDuration: mode === "hidden" ? 1 : 120,
    fadeInDuration: 0,
    fadeOutDuration: 0
  });
}

function broadcastHud(stepIndex, progressInfo, force = false) {
  for (const player of world.getAllPlayers()) {
    pushHudToPlayer(player, stepIndex, progressInfo, force);
  }
}

function cyclePlayerPanel(player, nextModeOverride = undefined) {
  const currentMode = getPlayerHudMode(player);
  const nextMode =
    nextModeOverride && HUD_MODES.includes(nextModeOverride)
      ? nextModeOverride
      : getNextHudMode(currentMode);

  setPlayerHudMode(player, nextMode);

  const stepIndex = getStepIndex();
  const progressInfo = evaluateObjectiveProgress(
    getCurrentObjective(stepIndex),
    collectPlayersSnapshot()
  );
  pushHudToPlayer(player, stepIndex, progressInfo, true);

  let pitch = 1.0;
  if (nextMode === "expanded") {
    pitch = 1.25;
  } else if (nextMode === "hidden") {
    pitch = 0.75;
    player.onScreenDisplay.setActionBar("§7Panel oculto · §e2x Shift §7para mostrar");
  }

  try {
    player.playSound("random.click", { pitch, volume: 0.65 });
  } catch {
    // Silenciar si el sonido no está disponible
  }
}

function completeCurrentObjective(completedObj, killerName = "") {
  const nextIndex = completedObj.index + 1;
  setStepIndex(nextIndex);

  const killerSuffix = killerName ? ` por §e${killerName}§a` : "";
  if (completedObj.isBoss) {
    world.sendMessage(
      `§6§l[HARDCORE] §a¡${completedObj.title} DERROTADO${killerSuffix}! §7(${completedObj.phase}/4 Bosses)`
    );
    celebrationText = `${completedObj.title} DERROTADO!`;
    for (const player of world.getAllPlayers()) {
      try {
        player.playSound("ui.toast.challenge_complete");
      } catch {
        // Silenciar si el sonido no está disponible
      }
    }
  } else {
    world.sendMessage(
      `§c§l[HARDCORE] §a✔ Objetivo completado: §f${completedObj.title} §7(${nextIndex}/${TOTAL_OBJECTIVES})`
    );
    celebrationText = completedObj.title;
    for (const player of world.getAllPlayers()) {
      try {
        player.playSound("random.levelup");
      } catch {
        // Silenciar si el sonido no está disponible
      }
    }
  }

  const nextObj = getCurrentObjective(nextIndex);
  if (nextObj) {
    const ph = getPhaseById(nextObj.phase);
    const phaseLabel = ph.isBossPhase ? `B${ph.id}/4 ${ph.name}` : ph.name;
    world.sendMessage(
      `§c[HARDCORE] §eSiguiente (${phaseLabel}): §f${nextObj.title} §7— ${nextObj.shortDesc}`
    );
  } else {
    world.sendMessage(
      "§6§l★ ¡VICTORIA HARDCORE! ★ §aTodos los 4 Bosses y 20 objetivos completados en orden 1 a 1."
    );
  }

  celebrationTicksLeft = 3;
  broadcastHud(nextIndex, { completed: false, progressText: "", ratio: 0 }, true);
}

// 1) Comandos de respaldo opcionales (sin colisión con comandos vanilla)
system.beforeEvents.startup.subscribe(({ customCommandRegistry }) => {
  customCommandRegistry.registerEnum("hc:panel_mode", HUD_MODES);

  customCommandRegistry.registerCommand(
    {
      name: "hc:objetivos",
      description: "Alterna el panel superpuesto entre compacto y expandido.",
      permissionLevel: CommandPermissionLevel.Any,
      cheatsRequired: false
    },
    (origin) => {
      const player = origin.sourceEntity;
      if (!(player instanceof Player)) {
        return {
          status: CustomCommandStatus.Failure,
          message: "Este comando solo puede usarlo un jugador."
        };
      }
      system.run(() => {
        const cur = getPlayerHudMode(player);
        cyclePlayerPanel(player, cur === "expanded" ? "compact" : "expanded");
      });
      return { status: CustomCommandStatus.Success };
    }
  );

  customCommandRegistry.registerCommand(
    {
      name: "hc:panel",
      description: "Cambia el modo del panel superpuesto (compact, expanded, hidden).",
      permissionLevel: CommandPermissionLevel.Any,
      cheatsRequired: false,
      optionalParameters: [
        {
          name: "hc:panel_mode",
          type: CustomCommandParamType.Enum
        }
      ]
    },
    (origin, modeArg) => {
      const player = origin.sourceEntity;
      if (!(player instanceof Player)) {
        return {
          status: CustomCommandStatus.Failure,
          message: "Este comando solo puede usarlo un jugador."
        };
      }
      system.run(() => cyclePlayerPanel(player, modeArg));
      return { status: CustomCommandStatus.Success };
    }
  );
});

function auditObjectivesAgainstEngine() {
  const targets = collectAuditableTargets();
  const checkedItems = new Set();
  let okCount = 0;
  let missingCount = 0;

  const checkItem = (step, id) => {
    const key = `${step}:${id}`;
    if (checkedItems.has(key)) return;
    checkedItems.add(key);
    try {
      if (ItemTypes.get(id)) {
        okCount += 1;
      } else {
        missingCount += 1;
        console.warn(`[HC_AUDIT_MISSING] kind=item step=${step} id=${id}`);
      }
    } catch {
      missingCount += 1;
      console.warn(`[HC_AUDIT_MISSING] kind=item_err step=${step} id=${id}`);
    }
  };

  for (const t of targets.itemIds) checkItem(t.step, t.id);
  for (const t of targets.sampleSuffixIds) checkItem(t.step, t.id);
  for (const t of targets.samplePrefixIds) checkItem(t.step, t.id);

  for (const t of targets.entityIds) {
    try {
      if (EntityTypes.get(t.id)) {
        okCount += 1;
      } else {
        missingCount += 1;
        console.warn(`[HC_AUDIT_MISSING] kind=entity step=${t.step} id=${t.id}`);
      }
    } catch {
      missingCount += 1;
      console.warn(`[HC_AUDIT_MISSING] kind=entity_err step=${t.step} id=${t.id}`);
    }
  }

  for (const t of targets.dimensionIds) {
    try {
      if (world.getDimension(t.id)) {
        okCount += 1;
      } else {
        missingCount += 1;
        console.warn(`[HC_AUDIT_MISSING] kind=dimension step=${t.step} id=${t.id}`);
      }
    } catch {
      missingCount += 1;
      console.warn(`[HC_AUDIT_MISSING] kind=dimension_err step=${t.step} id=${t.id}`);
    }
  }

  console.warn(
    `[HC_AUDIT] objectives=${TOTAL_OBJECTIVES}/${TOTAL_OBJECTIVES} ok=${okCount} missing=${missingCount}`
  );
}

// 2) Bucle principal sincronizado y detector de Doble Agacharse (SIN chat ni objetos)
world.afterEvents.worldLoad.subscribe(() => {
  if (world.getDynamicProperty(PROP_STEP_INDEX) === undefined) {
    setStepIndex(0);
  }

  auditObjectivesAgainstEngine();

  world.afterEvents.playerButtonInput.subscribe((event) => {
    if (event.button !== InputButton.Sneak || event.newButtonState !== ButtonState.Pressed) {
      return;
    }
    const player = event.player;
    const prevState = sneakStateByPlayer.get(player.id);
    const result = detectDoubleSneak(prevState, system.currentTick);
    sneakStateByPlayer.set(player.id, result.state);

    if (result.triggered) {
      cyclePlayerPanel(player);
    }
  });

  system.runInterval(() => {
    if (resetTriggered) {
      return;
    }
    const players = world.getAllPlayers();
    if (players.length === 0) {
      return;
    }

    const stepIndex = getStepIndex();
    const current = getCurrentObjective(stepIndex);

    if (celebrationTicksLeft > 0) {
      celebrationTicksLeft -= 1;
      if (celebrationTicksLeft === 0) {
        celebrationText = "";
        const nextProgress = evaluateObjectiveProgress(current, collectPlayersSnapshot());
        broadcastHud(stepIndex, nextProgress, true);
      }
      return;
    }

    const snapshot = collectPlayersSnapshot();
    const progressInfo = evaluateObjectiveProgress(current, snapshot);

    if (current && progressInfo.completed && current.check.type !== "kill_entity") {
      completeCurrentObjective(current);
      return;
    }

    hudRefreshCounter += 1;
    const forceRefresh = hudRefreshCounter >= 5;
    if (forceRefresh) {
      hudRefreshCounter = 0;
    }
    broadcastHud(stepIndex, progressInfo, forceRefresh);
  }, 20);
});

// 3) Auto-reset Hardcore si muere cualquier jugador + detección estricta de Bosses
world.afterEvents.entityDie.subscribe((event) => {
  const deadEntity = event.deadEntity;
  if (!deadEntity) {
    return;
  }

  if (deadEntity instanceof Player) {
    if (resetTriggered) {
      return;
    }
    resetTriggered = true;
    const deadName = deadEntity.name || "Jugador";
    const dayNumber = getCurrentDayNumber();
    const deathPayload = `${HUD_TITLE_PREFIX}${formatDeathResetPayload(deadName, dayNumber)}`;

    world.sendMessage(
      `§4§l☠ ¡MUERTE HARDCORE! §c${deadName} ha muerto en el Día ${dayNumber}. §7El servidor reiniciará el mundo en 5s...`
    );

    for (const player of world.getAllPlayers()) {
      try {
        player.playSound("mob.wither.death", { volume: 0.9, pitch: 0.9 });
        player.onScreenDisplay.setTitle(deathPayload, {
          stayDuration: 200,
          fadeInDuration: 0,
          fadeOutDuration: 0
        });
      } catch {
        // Ignorar si algún jugador está saliendo
      }
    }

    // Señal leída por scripts/hardcore_watchdog.py en la consola del servidor
    console.warn(`[HC_RESET_TRIGGER] player=${deadName}`);
    return;
  }

  if (resetTriggered) {
    return;
  }

  const stepIndex = getStepIndex();
  if (!checkEntityKillForStep(stepIndex, deadEntity.typeId)) {
    return;
  }
  const current = getCurrentObjective(stepIndex);
  const killer = event.damageSource?.damagingEntity;
  const killerName = killer instanceof Player ? killer.name : "";
  completeCurrentObjective(current, killerName);
});

// 4) Bienvenida y limpieza de caché al entrar/salir
world.afterEvents.playerSpawn.subscribe((event) => {
  if (!event.initialSpawn) {
    return;
  }
  const player = event.player;
  const stepIndex = getStepIndex();
  const current = getCurrentObjective(stepIndex);
  const progressInfo = evaluateObjectiveProgress(current, collectPlayersSnapshot());

  player.sendMessage(
    "§c§l[HARDCORE] §r§7Objetivos compartidos · §aLogros Activos§7 · §e2x Shift §7para expandir/ocultar. Si muere 1 jugador, el mundo se reinicia."
  );
  system.runTimeout(() => {
    try {
      pushHudToPlayer(player, stepIndex, progressInfo, true);
    } catch {
      // El jugador pudo desconectarse
    }
  }, 20);
});

world.afterEvents.playerLeave.subscribe((event) => {
  lastPayloadByPlayer.delete(event.playerId);
  sneakStateByPlayer.delete(event.playerId);
});
