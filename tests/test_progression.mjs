// Pruebas automatizadas de progresión estricta 1 a 1 (27 objetivos: 15 Fundamentos + 4 Bosses),
// contador de días in-game, sincronización en equipo, muerte Hardcore y ancho <= 27 chars.

import assert from "node:assert/strict";
import {
  CHAPTERS,
  OBJECTIVES,
  PHASES,
  TOTAL_OBJECTIVES,
  checkEntityKillForStep,
  evaluateObjectiveProgress,
  getBossesSummary,
  getCurrentObjective,
  getPhasesSummary,
  getVisibleObjectiveList
} from "../packs/hardcore_objectives_bp/scripts/objectives.js";
import {
  HUD_MODES,
  HUD_TITLE_PREFIX,
  detectDoubleSneak,
  formatActionBarText,
  formatBossesSummaryBody,
  formatDeathResetPayload,
  formatHudPanelPayload,
  formatHudTitleCommand,
  formatMenuBody,
  getNextHudMode
} from "../packs/hardcore_objectives_bp/scripts/hudFormatter.js";

function assertStepBlocksLaterBosses(stepIndex) {
  const current = getCurrentObjective(stepIndex);
  for (const boss of CHAPTERS) {
    const allowed = checkEntityKillForStep(stepIndex, boss.bossEntityId);
    if (
      current &&
      current.check.type === "kill_entity" &&
      current.check.entityId === boss.bossEntityId
    ) {
      assert.equal(allowed, true, `Paso ${stepIndex} debería aceptar matar a ${boss.bossEntityId}`);
    } else {
      assert.equal(
        allowed,
        false,
        `Paso ${stepIndex} NO debe aceptar matar a ${boss.bossEntityId} fuera de orden`
      );
    }
  }
}

function assertVisibilityInvariant(stepIndex) {
  const list = getVisibleObjectiveList(stepIndex);
  assert.equal(list.length, TOTAL_OBJECTIVES);
  const completed = list.filter((x) => x.status === "completed");
  const active = list.filter((x) => x.status === "active");
  const locked = list.filter((x) => x.status === "locked");

  assert.equal(completed.length, Math.min(stepIndex, TOTAL_OBJECTIVES));
  if (stepIndex < TOTAL_OBJECTIVES) {
    assert.equal(active.length, 1, `Debe existir exactamente 1 objetivo activo en paso ${stepIndex}`);
    assert.equal(active[0].index, stepIndex);
    assert.equal(locked.length, TOTAL_OBJECTIVES - stepIndex - 1);
    for (const item of locked) {
      assert.equal(item.icon, "textures/ui/icon_lock");
      assert.match(item.title, /Bloqueado/);
    }
  } else {
    assert.equal(active.length, 0);
    assert.equal(locked.length, 0);
  }
}

function assertWidthAndNoPercent(label, payload) {
  for (const rawLine of payload.split("\n")) {
    const visible = rawLine.replace(/§[0-9a-fl-or]/gi, "");
    assert.ok(
      visible.length <= 27,
      `Línea demasiado larga (${visible.length} > 27) en ${label}: "${visible}"`
    );
    assert.ok(!visible.includes("%"), `No usar '%' en ${label}: "${visible}"`);
  }
}

assert.equal(PHASES.length, 5, "Deben existir 5 fases (Fundamentos + 4 Bosses)");
assert.equal(CHAPTERS.length, 4, "Deben existir exactamente 4 Bosses");
assert.equal(OBJECTIVES.length, 27, "Deben existir 27 objetivos (15 Base + 12 Bosses)");

const stepSnapshots = [
  // Fase 0: Fundamentos Comunes (15 pasos)
  { step: 0, fail: [{ items: {} }], pass: [{ items: { "minecraft:crafting_table": 1 } }] },
  {
    step: 1,
    fail: [{ items: { "minecraft:wooden_pickaxe": 1 } }],
    pass: [{ items: { "minecraft:wooden_pickaxe": 1 } }, { items: { "minecraft:wooden_axe": 1 } }]
  },
  {
    step: 2,
    fail: [{ items: { "minecraft:stone_pickaxe": 1, "minecraft:wooden_axe": 1 } }],
    pass: [{ items: { "minecraft:stone_pickaxe": 1, "minecraft:stone_axe": 1 } }]
  },
  {
    step: 3,
    fail: [{ items: { "minecraft:coal": 7, "minecraft:torch": 8 } }],
    pass: [{ items: { "minecraft:coal": 4, "minecraft:charcoal": 4 } }, { items: { "minecraft:torch": 8 } }]
  },
  {
    step: 4,
    fail: [{ items: { "minecraft:furnace": 1 } }],
    pass: [{ items: { "minecraft:furnace": 1 } }, { items: { "minecraft:white_bed": 1 } }]
  },
  {
    step: 5,
    fail: [{ items: { "minecraft:cooked_beef": 4, "minecraft:bread": 3 } }],
    pass: [{ items: { "minecraft:cooked_beef": 5 } }, { items: { "minecraft:bread": 3 } }]
  },
  {
    step: 6,
    fail: [{ items: { "minecraft:raw_iron": 15 } }],
    pass: [{ items: { "minecraft:raw_iron": 10 } }, { items: { "minecraft:iron_ingot": 6 } }]
  },
  {
    step: 7,
    fail: [{ items: { "minecraft:raw_iron": 16, "minecraft:iron_ingot": 12 } }],
    pass: [{ items: { "minecraft:iron_ingot": 8 } }, { items: { "minecraft:iron_ingot": 8 } }]
  },
  {
    step: 8,
    fail: [{ items: { "minecraft:iron_pickaxe": 1, "minecraft:iron_sword": 1, "minecraft:iron_axe": 1 } }],
    pass: [
      { items: { "minecraft:diamond_pickaxe": 1, "minecraft:iron_sword": 1 } },
      { items: { "minecraft:iron_axe": 1, "minecraft:water_bucket": 1 } }
    ]
  },
  {
    step: 9,
    fail: [{ items: { "minecraft:shield": 1, "minecraft:iron_helmet": 1, "minecraft:iron_chestplate": 1 } }],
    pass: [
      { items: { "minecraft:shield": 1, "minecraft:iron_helmet": 1, "minecraft:iron_chestplate": 1 } },
      { items: { "minecraft:iron_leggings": 1, "minecraft:diamond_boots": 1 } }
    ]
  },
  {
    step: 10,
    fail: [{ dimensionId: "minecraft:overworld", y: -15, items: {} }],
    pass: [{ dimensionId: "minecraft:overworld", y: -32, items: {} }]
  },
  {
    step: 11,
    fail: [{ items: { "minecraft:diamond": 7 } }],
    pass: [{ items: { "minecraft:diamond": 5 } }, { items: { "minecraft:diamond": 3 } }]
  },
  {
    step: 12,
    fail: [{ items: { "minecraft:diamond_pickaxe": 1 } }],
    pass: [{ items: { "minecraft:netherite_pickaxe": 1 } }, { items: { "minecraft:diamond_sword": 1 } }]
  },
  {
    step: 13,
    fail: [{ items: { "minecraft:diamond_boots": 1 } }],
    pass: [{ items: { "minecraft:diamond_helmet": 1 } }, { items: { "minecraft:diamond_chestplate": 1 } }]
  },
  {
    step: 14,
    fail: [{ dimensionId: "minecraft:overworld", items: {} }],
    pass: [{ dimensionId: "minecraft:overworld", items: {} }, { dimensionId: "minecraft:nether", items: {} }]
  },

  // Boss 1/4: Guardián Anciano
  {
    step: 15,
    fail: [{ items: { "minecraft:milk_bucket": 1 } }],
    pass: [{ items: { "minecraft:milk_bucket": 1 } }, { items: { "minecraft:milk_bucket": 1 } }]
  },
  {
    step: 16,
    fail: [{ items: { "minecraft:sponge": 1 } }],
    pass: [{ items: { "minecraft:sea_lantern": 1 } }]
  },
  { step: 17, kill: "minecraft:elder_guardian" },

  // Boss 2/4: Dragón del End
  {
    step: 18,
    fail: [{ items: { "minecraft:blaze_rod": 5 } }],
    pass: [{ items: { "minecraft:blaze_rod": 3 } }, { items: { "minecraft:blaze_rod": 3 } }]
  },
  {
    step: 19,
    fail: [{ items: { "minecraft:ender_eye": 11 } }],
    pass: [{ items: { "minecraft:ender_eye": 6 } }, { items: { "minecraft:ender_eye": 6 } }]
  },
  { step: 20, kill: "minecraft:ender_dragon" },

  // Boss 3/4: El Wither
  {
    step: 21,
    fail: [{ items: { "minecraft:soul_sand": 4, "minecraft:wither_skeleton_skull": 2 } }],
    pass: [{ items: { "minecraft:soul_sand": 2, "minecraft:soul_soil": 2 } }, { items: { "minecraft:wither_skeleton_skull": 3 } }]
  },
  {
    step: 22,
    fail: [{ items: { "minecraft:netherite_scrap": 4, "minecraft:netherite_upgrade_smithing_template": 1 } }],
    pass: [{ items: { "minecraft:netherite_chestplate": 1 } }]
  },
  { step: 23, kill: "minecraft:wither" },

  // Boss 4/4: El Warden
  {
    step: 24,
    fail: [{ items: { "minecraft:white_wool": 10, "minecraft:golden_apple": 1 } }],
    pass: [{ items: { "minecraft:white_wool": 10, "minecraft:black_wool": 6 } }, { items: { "minecraft:enchanted_golden_apple": 1 } }]
  },
  {
    step: 25,
    fail: [{ items: { "minecraft:sculk": 12 } }],
    pass: [{ items: { "minecraft:echo_shard": 1 } }]
  },
  { step: 26, kill: "minecraft:warden" }
];

for (const testCase of stepSnapshots) {
  assertVisibilityInvariant(testCase.step);
  assertStepBlocksLaterBosses(testCase.step);

  const obj = getCurrentObjective(testCase.step);
  assert.ok(obj, `Falta objetivo en paso ${testCase.step}`);

  if (testCase.kill) {
    assert.equal(checkEntityKillForStep(testCase.step, testCase.kill), true);
  } else {
    const failRes = evaluateObjectiveProgress(obj, testCase.fail);
    assert.equal(failRes.completed, false, `Paso ${testCase.step} no debía completarse aún`);
    const passRes = evaluateObjectiveProgress(obj, testCase.pass);
    assert.equal(passRes.completed, true, `Paso ${testCase.step} debía completarse (sync equipo)`);
  }

  const sampleProgress = testCase.kill
    ? { completed: false, progressText: "Derrota al Boss", ratio: 0 }
    : evaluateObjectiveProgress(obj, testCase.fail);

  const shortTitle = obj.isBoss ? obj.title.replace(/^BOSS \d+\/4:\s*/, "BOSS ") : obj.title;
  const compactHud = formatHudPanelPayload(testCase.step, sampleProgress, "", "compact", 42);
  const expandedHud = formatHudPanelPayload(testCase.step, sampleProgress, "", "expanded", 42);

  assert.ok(compactHud.includes(shortTitle), `Falta título en compacto paso ${testCase.step}`);
  assert.ok(expandedHud.includes(shortTitle), `Falta título en expandido paso ${testCase.step}`);
  assert.ok(compactHud.includes("Día 42"), `Falta contador de días en compacto paso ${testCase.step}`);
  assert.ok(expandedHud.includes("Día 42"), `Falta contador de días en expandido paso ${testCase.step}`);
  assert.ok(
    compactHud.split("\n").length <= 6,
    `Modo compacto demasiado alto (${compactHud.split("\n").length} > 6) en paso ${testCase.step}`
  );
  assertWidthAndNoPercent(`paso ${testCase.step} [compact]`, compactHud);
  assertWidthAndNoPercent(`paso ${testCase.step} [expanded]`, expandedHud);

  const titleCmd = formatHudTitleCommand(testCase.step, sampleProgress, "", "compact", 1);
  assert.ok(titleCmd.startsWith(HUD_TITLE_PREFIX));
  assert.ok(titleCmd.includes("Día 1"));
  assert.ok(formatActionBarText(testCase.step, sampleProgress).includes(shortTitle));
  assert.ok(formatMenuBody(testCase.step, sampleProgress).includes(shortTitle));
  assert.ok(formatBossesSummaryBody(testCase.step).includes("Guardián Anciano"));
}

// Estado final: Victoria Hardcore (paso 27)
assertVisibilityInvariant(27);
assertStepBlocksLaterBosses(27);
assert.equal(getCurrentObjective(27), null);
assert.equal(getBossesSummary(27).filter((b) => b.status === "completed").length, 4);
assert.equal(getPhasesSummary(27).filter((p) => p.status === "completed").length, 5);

const victoryCompact = formatHudPanelPayload(27, { completed: true, progressText: "", ratio: 1 }, "", "compact", 42);
const victoryExpanded = formatHudPanelPayload(27, { completed: true, progressText: "", ratio: 1 }, "", "expanded", 42);
assert.ok(victoryCompact.includes("HARDCORE GANADO") && victoryCompact.includes("Día 42"));
assert.ok(victoryExpanded.includes("Día 42"));
assertWidthAndNoPercent("victory [compact]", victoryCompact);
assertWidthAndNoPercent("victory [expanded]", victoryExpanded);

// Celebración y muerte Hardcore con días
const celebHud = formatHudPanelPayload(18, { completed: false, progressText: "", ratio: 0 }, "BOSS 1/4: Guardián Anciano DERROTADO!", "compact", 15);
assert.ok(celebHud.includes("PASO COMPLETADO") && celebHud.includes("Día 15"));
assertWidthAndNoPercent("celebration", celebHud);

const deathHud = formatDeathResetPayload("Mer Hel8775", 12);
assert.ok(deathHud.includes("MUERTE HARDCORE") && deathHud.includes("Día 12"));
assertWidthAndNoPercent("death", deathHud);

// Modos HUD y detector Doble Agacharse
assert.deepEqual(HUD_MODES, ["compact", "expanded", "hidden"]);
assert.equal(getNextHudMode("compact"), "expanded");
assert.equal(getNextHudMode("expanded"), "hidden");
assert.equal(getNextHudMode("hidden"), "compact");
assert.equal(getNextHudMode("unknown"), "compact");
assert.equal(
  formatHudTitleCommand(0, { completed: false, progressText: "", ratio: 0 }, "", "hidden", 1),
  HUD_TITLE_PREFIX
);

let ds = detectDoubleSneak(undefined, 100);
assert.equal(ds.triggered, false);
ds = detectDoubleSneak(ds.state, 106);
assert.equal(ds.triggered, true);
ds = detectDoubleSneak(ds.state, 110);
assert.equal(ds.triggered, false);
ds = detectDoubleSneak(ds.state, 120);
assert.equal(ds.triggered, false);
ds = detectDoubleSneak(ds.state, 135);
assert.equal(ds.triggered, false);
ds = detectDoubleSneak(ds.state, 138);
assert.equal(ds.triggered, true);

console.log("[OK] test_progression.mjs: TODOS LOS TESTS PASARON (27/27 objetivos, contador de Días, sync equipo, muerte Hardcore, <=27 chars)");
