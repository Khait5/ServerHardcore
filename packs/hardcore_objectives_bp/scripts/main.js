// Script principal del servidor Hardcore 4 Bosses (Bedrock Script API v2.1.0 estable).
// - Early-execution compliant (no accede a world en scope raíz).
// - 100% compatible con Logros (sin Beta APIs, cheatsRequired: false).
// - Progreso sincronizado en equipo + tiempo de juego activo + muertes históricas.
// - Coordenadas XYZ en ambos paneles; iconos pixel-art de minerales en panel ampliado.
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
import { SERVER_RESETS } from "./serverStats.js";

const PROP_STEP_INDEX = "hc_step_index";
const PROP_HUD_MODE = "hc_hud_mode";
const PROP_PLAYTIME = "hc_playtime_seconds";

const EQUIPMENT_SLOTS = [
  EquipmentSlot.Head,
  EquipmentSlot.Chest,
  EquipmentSlot.Legs,
  EquipmentSlot.Feet,
  EquipmentSlot.Offhand
];

const lastPayloadByPlayer = new Map();
const sneakStateByPlayer = new Map();

let playtimeSeconds = 0;
let playtimeSaveCounter = 0;
let tickHalfSecond = 0;
let hudRefreshCounter = 0;
let celebrationTicksLeft = 0;
let celebrationText = "";
let resetTriggered = false;
let lastProgressInfo = { completed: false, progressText: "En progreso", ratio: 0 };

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

function loadPlaytime() {
  const value = world.getDynamicProperty(PROP_PLAYTIME);
  if (typeof value !== "number" || Number.isNaN(value) || value < 0) {
    return 0;
  }
  return Math.floor(value);
}

function savePlaytime() {
  try {
    world.setDynamicProperty(PROP_PLAYTIME, playtimeSeconds);
  } catch {
    // Ignorar si el mundo está cerrando
  }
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

function getPlayerCoords(player) {
  try {
    const loc = player.location;
    if (loc && typeof loc.x === "number" && typeof loc.y === "number" && typeof loc.z === "number") {
      return {
        x: Math.floor(loc.x),
        y: Math.floor(loc.y),
        z: Math.floor(loc.z),
        dimensionId: player.dimension?.id || "minecraft:overworld"
      };
    }
  } catch {
    // Ignorar si el jugador está en transición de dimensión
  }
  return null;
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
  const hudStats = {
    dayNumber: getCurrentDayNumber(),
    playtimeSeconds,
    resetsCount: SERVER_RESETS,
    coords: getPlayerCoords(player)
  };
  const payload = formatHudTitleCommand(
    stepIndex,
    progressInfo,
    celebrationText,
    mode,
    hudStats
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
  lastProgressInfo = progressInfo;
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
      "§6§l★ ¡VICTORIA HARDCORE! ★ §aTodos los 4 Bosses y 27 objetivos completados en orden 1 a 1."
    );
  }

  celebrationTicksLeft = 3;
  lastProgressInfo = { completed: false, progressText: "", ratio: 0 };
  broadcastHud(nextIndex, lastProgressInfo, true);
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

// 2) Bucle principal sincronizado, tiempo de juego activo y detector de Doble Agacharse
world.afterEvents.worldLoad.subscribe(() => {
  if (world.getDynamicProperty(PROP_STEP_INDEX) === undefined) {
    setStepIndex(0);
  }
  playtimeSeconds = loadPlaytime();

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

  // Cada 10 ticks (0.5s): refresca coordenadas XYZ fluidamente.
  // Cada 20 ticks (1.0s): evalúa objetivos y suma +1s de tiempo de juego si hay jugadores.
  system.runInterval(() => {
    if (resetTriggered) {
      return;
    }
    const players = world.getAllPlayers();
    if (players.length === 0) {
      return;
    }

    tickHalfSecond = (tickHalfSecond + 1) % 2;
    const stepIndex = getStepIndex();
    const current = getCurrentObjective(stepIndex);

    if (tickHalfSecond === 0) {
      // Tiempo de juego activo (solo cuenta con jugadores conectados)
      playtimeSeconds += 1;
      playtimeSaveCounter += 1;
      if (playtimeSaveCounter >= 5) {
        playtimeSaveCounter = 0;
        savePlaytime();
      }

      if (celebrationTicksLeft > 0) {
        celebrationTicksLeft -= 1;
        if (celebrationTicksLeft === 0) {
          celebrationText = "";
          lastProgressInfo = evaluateObjectiveProgress(current, collectPlayersSnapshot());
          broadcastHud(stepIndex, lastProgressInfo, true);
        }
        return;
      }

      const snapshot = collectPlayersSnapshot();
      const progressInfo = evaluateObjectiveProgress(current, snapshot);
      lastProgressInfo = progressInfo;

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
      return;
    }

    // Medio segundo: solo actualizar si cambiaron coordenadas XYZ / altura Y
    if (celebrationTicksLeft === 0) {
      broadcastHud(stepIndex, lastProgressInfo, false);
    }
  }, 10);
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
    savePlaytime();
    const deadName = deadEntity.name || "Jugador";
    const dayNumber = getCurrentDayNumber();
    const totalResets = SERVER_RESETS + 1;
    const deathPayload = `${HUD_TITLE_PREFIX}${formatDeathResetPayload(deadName, dayNumber, totalResets)}`;

    world.sendMessage(
      `§4§l☠ ¡MUERTE HARDCORE! §c${deadName} ha muerto en el Día ${dayNumber}. §7Muertes totales: ${totalResets}. Reiniciando en 5s...`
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
  lastProgressInfo = progressInfo;

  player.sendMessage(
    `§c§l[HARDCORE] §r§7Objetivos compartidos · §aLogros Activos§7 · §e2x Shift §7(expandir/ocultar) · §cMuertes: ${SERVER_RESETS}`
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
  savePlaytime();
  lastPayloadByPlayer.delete(event.playerId);
  sneakStateByPlayer.delete(event.playerId);
});
