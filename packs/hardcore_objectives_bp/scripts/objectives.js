// Motor puro de objetivos secuenciales 1 a 1 para Minecraft Bedrock Hardcore.
// Estructura: Fase 0 (15 Fundamentos Comunes) + 4 Bosses ordenados por accesibilidad/dificultad (12 pasos).
// Total: 27 objetivos 100% sincronizados en equipo (inventarios, armadura equipada, dimensiones y kills).
// Sin imports de @minecraft/server para permitir pruebas automatizadas en Node.js.

export const PHASES = [
  {
    id: 0,
    name: "Fundamentos",
    shortName: "Base",
    isBossPhase: false,
    bossEntityId: null,
    bossIcon: "textures/ui/icon_active",
    colorCode: "§e",
    location: "Overworld / Nether"
  },
  {
    id: 1,
    name: "Guardián Anciano",
    shortName: "Guardián A.",
    isBossPhase: true,
    bossEntityId: "minecraft:elder_guardian",
    bossIcon: "textures/ui/icon_elder_guardian",
    colorCode: "§b",
    location: "Monumento Oceánico"
  },
  {
    id: 2,
    name: "Dragón del End",
    shortName: "Dragón End",
    isBossPhase: true,
    bossEntityId: "minecraft:ender_dragon",
    bossIcon: "textures/ui/icon_ender_dragon",
    colorCode: "§d",
    location: "El End"
  },
  {
    id: 3,
    name: "El Wither",
    shortName: "El Wither",
    isBossPhase: true,
    bossEntityId: "minecraft:wither",
    bossIcon: "textures/ui/icon_wither",
    colorCode: "§7",
    location: "Invocable (Nether/Overworld)"
  },
  {
    id: 4,
    name: "El Warden",
    shortName: "El Warden",
    isBossPhase: true,
    bossEntityId: "minecraft:warden",
    bossIcon: "textures/ui/icon_warden",
    colorCode: "§3",
    location: "Ciudad Antigua (Deep Dark)"
  }
];

export const CHAPTERS = PHASES.filter((p) => p.isBossPhase);

const PICKAXE_WOOD_OR_BETTER = [
  "minecraft:wooden_pickaxe",
  "minecraft:stone_pickaxe",
  "minecraft:iron_pickaxe",
  "minecraft:golden_pickaxe",
  "minecraft:diamond_pickaxe",
  "minecraft:netherite_pickaxe"
];

const AXE_WOOD_OR_BETTER = [
  "minecraft:wooden_axe",
  "minecraft:stone_axe",
  "minecraft:iron_axe",
  "minecraft:golden_axe",
  "minecraft:diamond_axe",
  "minecraft:netherite_axe"
];

const PICKAXE_STONE_OR_BETTER = [
  "minecraft:stone_pickaxe",
  "minecraft:iron_pickaxe",
  "minecraft:golden_pickaxe",
  "minecraft:diamond_pickaxe",
  "minecraft:netherite_pickaxe"
];

const AXE_STONE_OR_BETTER = [
  "minecraft:stone_axe",
  "minecraft:iron_axe",
  "minecraft:golden_axe",
  "minecraft:diamond_axe",
  "minecraft:netherite_axe"
];

const PICKAXE_IRON_OR_BETTER = [
  "minecraft:iron_pickaxe",
  "minecraft:diamond_pickaxe",
  "minecraft:netherite_pickaxe"
];

const SWORD_IRON_OR_BETTER = [
  "minecraft:iron_sword",
  "minecraft:diamond_sword",
  "minecraft:netherite_sword"
];

const AXE_IRON_OR_BETTER = [
  "minecraft:iron_axe",
  "minecraft:diamond_axe",
  "minecraft:netherite_axe"
];

const ARMOR_IRON_OR_BETTER = [
  "minecraft:iron_helmet",
  "minecraft:iron_chestplate",
  "minecraft:iron_leggings",
  "minecraft:iron_boots",
  "minecraft:diamond_helmet",
  "minecraft:diamond_chestplate",
  "minecraft:diamond_leggings",
  "minecraft:diamond_boots",
  "minecraft:netherite_helmet",
  "minecraft:netherite_chestplate",
  "minecraft:netherite_leggings",
  "minecraft:netherite_boots"
];

const PICKAXE_DIAMOND_OR_BETTER = [
  "minecraft:diamond_pickaxe",
  "minecraft:netherite_pickaxe"
];

const SWORD_DIAMOND_OR_BETTER = [
  "minecraft:diamond_sword",
  "minecraft:netherite_sword"
];

const ARMOR_DIAMOND_OR_BETTER = [
  "minecraft:diamond_helmet",
  "minecraft:diamond_chestplate",
  "minecraft:diamond_leggings",
  "minecraft:diamond_boots",
  "minecraft:netherite_helmet",
  "minecraft:netherite_chestplate",
  "minecraft:netherite_leggings",
  "minecraft:netherite_boots"
];

const GOOD_FOOD_IDS = [
  "minecraft:cooked_beef",
  "minecraft:cooked_porkchop",
  "minecraft:cooked_mutton",
  "minecraft:cooked_chicken",
  "minecraft:cooked_rabbit",
  "minecraft:cooked_salmon",
  "minecraft:cooked_cod",
  "minecraft:baked_potato",
  "minecraft:bread",
  "minecraft:pumpkin_pie",
  "minecraft:golden_carrot",
  "minecraft:golden_apple",
  "minecraft:enchanted_golden_apple"
];

export const OBJECTIVES = [
  // ===================== FASE 0: FUNDAMENTOS COMUNES (15 PASOS) =====================
  {
    id: "base_table",
    index: 0,
    phase: 0,
    phaseStep: 1,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 1,
    isBoss: false,
    title: "Mesa de Crafteo",
    shortDesc: "Fabrica 1 Mesa de Crafteo",
    detailTip: "Tala madera y conviértela en tablones para la mesa.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "Mesa", itemIds: ["minecraft:crafting_table"], count: 1 }
      ]
    }
  },
  {
    id: "base_wood_tools",
    index: 1,
    phase: 0,
    phaseStep: 2,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 2,
    isBoss: false,
    title: "Herramientas Madera",
    shortDesc: "1 Pico y 1 Hacha de madera",
    detailTip: "Haz palos y craftea pico y hacha para empezar.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "Pico", itemIds: PICKAXE_WOOD_OR_BETTER, count: 1 },
        { label: "Hacha", itemIds: AXE_WOOD_OR_BETTER, count: 1 }
      ]
    }
  },
  {
    id: "base_stone_tools",
    index: 2,
    phase: 0,
    phaseStep: 3,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 3,
    isBoss: false,
    title: "Era de Piedra",
    shortDesc: "Pico y Hacha de piedra",
    detailTip: "Mina roca con el pico y mejora tus herramientas.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "PicoP", itemIds: PICKAXE_STONE_OR_BETTER, count: 1 },
        { label: "HachaP", itemIds: AXE_STONE_OR_BETTER, count: 1 }
      ]
    }
  },
  {
    id: "base_coal_torches",
    index: 3,
    phase: 0,
    phaseStep: 4,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 4,
    isBoss: false,
    title: "Carbón y Antorchas",
    shortDesc: "8 Carbón y 8 Antorchas",
    detailTip: "Ilumina tu refugio y evita spawns en cuevas.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "Carbón", itemIds: ["minecraft:coal", "minecraft:charcoal"], count: 8 },
        { label: "Antorch", itemIds: ["minecraft:torch", "minecraft:soul_torch"], count: 8 }
      ]
    }
  },
  {
    id: "base_furnace_bed",
    index: 4,
    phase: 0,
    phaseStep: 5,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 5,
    isBoss: false,
    title: "Horno y Cama",
    shortDesc: "Consigue 1 Horno y 1 Cama",
    detailTip: "Dormir evita la noche y los fantasmas en Hardcore.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_mixed",
      requirements: [
        { label: "Horno", itemIds: ["minecraft:furnace"], count: 1 },
        { label: "Cama", itemIds: ["minecraft:bed"], suffix: "_bed", count: 1 }
      ]
    }
  },
  {
    id: "base_food",
    index: 5,
    phase: 0,
    phaseStep: 6,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 6,
    isBoss: false,
    title: "Fuente de Alimento",
    shortDesc: "Reúne 8 comidas cocinadas",
    detailTip: "Carne cocida, pan, pescado o zanahoria dorada.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "Comida", itemIds: GOOD_FOOD_IDS, count: 8 }
      ]
    }
  },
  {
    id: "base_mine_iron",
    index: 6,
    phase: 0,
    phaseStep: 7,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 7,
    isBoss: false,
    title: "Minar Hierro",
    shortDesc: "Consigue 16 Hierro Crudo",
    detailTip: "Baja a cuevas con pico de piedra (acepta lingotes).",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        {
          label: "HierroC",
          itemIds: ["minecraft:raw_iron", "minecraft:iron_ingot"],
          count: 16
        }
      ]
    }
  },
  {
    id: "base_smelt_iron",
    index: 7,
    phase: 0,
    phaseStep: 8,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 8,
    isBoss: false,
    title: "Fundir Hierro",
    shortDesc: "Funde 16 Lingotes Hierro",
    detailTip: "Usa tu horno y carbón para obtener los lingotes.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "LingH", itemIds: ["minecraft:iron_ingot"], count: 16 }
      ]
    }
  },
  {
    id: "base_iron_tools",
    index: 8,
    phase: 0,
    phaseStep: 9,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 9,
    isBoss: false,
    title: "Equipo de Hierro",
    shortDesc: "Pico, Esp, Hacha y CuboAgua",
    detailTip: "El cubo de agua salva caídas y frena lava.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "PicoH", itemIds: PICKAXE_IRON_OR_BETTER, count: 1 },
        { label: "EspH", itemIds: SWORD_IRON_OR_BETTER, count: 1 },
        { label: "HachH", itemIds: AXE_IRON_OR_BETTER, count: 1 },
        { label: "Agua", itemIds: ["minecraft:water_bucket"], count: 1 }
      ]
    }
  },
  {
    id: "base_iron_armor",
    index: 9,
    phase: 0,
    phaseStep: 10,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 10,
    isBoss: false,
    title: "Armadura y Escudo",
    shortDesc: "1 Escudo y 4 Arm. Hierro",
    detailTip: "Armadura completa de hierro antes de bajar profundo.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "Esc", itemIds: ["minecraft:shield"], count: 1 },
        { label: "ArmH", itemIds: ARMOR_IRON_OR_BETTER, count: 4 }
      ]
    }
  },
  {
    id: "base_deep_cave",
    index: 10,
    phase: 0,
    phaseStep: 11,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 11,
    isBoss: false,
    title: "Buscar Diamante",
    shortDesc: "Baja a Y <= -30 Overworld",
    detailTip: "Excava en escalera o cueva hasta pizarra profunda.",
    icon: "textures/ui/icon_active",
    check: {
      type: "depth",
      dimensionId: "minecraft:overworld",
      maxY: -30
    }
  },
  {
    id: "base_mine_diamond",
    index: 11,
    phase: 0,
    phaseStep: 12,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 12,
    isBoss: false,
    title: "Minar Diamantes",
    shortDesc: "Consigue 8 Diamantes",
    detailTip: "Mejor altura: Y=-58 con antorchas y pico hierro.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "Diam", itemIds: ["minecraft:diamond"], count: 8 }
      ]
    }
  },
  {
    id: "base_diamond_tools",
    index: 12,
    phase: 0,
    phaseStep: 13,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 13,
    isBoss: false,
    title: "Herramientas Diamante",
    shortDesc: "Pico y Espada de Diamante",
    detailTip: "Te permite picar obsidiana y pegar más fuerte.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "PicoD", itemIds: PICKAXE_DIAMOND_OR_BETTER, count: 1 },
        { label: "EspD", itemIds: SWORD_DIAMOND_OR_BETTER, count: 1 }
      ]
    }
  },
  {
    id: "base_diamond_armor",
    index: 13,
    phase: 0,
    phaseStep: 14,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 14,
    isBoss: false,
    title: "Armadura de Diamante",
    shortDesc: "2 piezas Arm. Diamante",
    detailTip: "Aumenta mucho tu aguante en el Nether y con Bosses.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "ArmD", itemIds: ARMOR_DIAMOND_OR_BETTER, count: 2 }
      ]
    }
  },
  {
    id: "base_nether",
    index: 14,
    phase: 0,
    phaseStep: 15,
    phaseTotal: 15,
    chapter: 0,
    chapterStep: 15,
    isBoss: false,
    title: "Portal al Nether",
    shortDesc: "Cruza al Inframundo",
    detailTip: "Haz portal de obsidiana y lleva una pieza de oro.",
    icon: "textures/ui/icon_active",
    check: {
      type: "dimension",
      dimensionId: "minecraft:nether"
    }
  },

  // ===================== BOSS 1/4: GUARDIAN ANCIANO (3 PASOS) =====================
  {
    id: "b1_milk",
    index: 15,
    phase: 1,
    phaseStep: 1,
    phaseTotal: 3,
    chapter: 1,
    chapterStep: 1,
    isBoss: false,
    title: "Antídoto Marino",
    shortDesc: "Consigue 2 Cubos de Leche",
    detailTip: "La leche limpia la Fatiga Minera del Monumento.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "Leche", itemIds: ["minecraft:milk_bucket"], count: 2 }
      ]
    }
  },
  {
    id: "b1_monument",
    index: 16,
    phase: 1,
    phaseStep: 2,
    phaseTotal: 3,
    chapter: 1,
    chapterStep: 2,
    isBoss: false,
    title: "Monumento Oceánico",
    shortDesc: "1 Prismarina o Linterna",
    detailTip: "Encuentra un monumento y extrae prismarina.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        {
          label: "Prism",
          itemIds: [
            "minecraft:prismarine",
            "minecraft:prismarine_bricks",
            "minecraft:dark_prismarine",
            "minecraft:prismarine_shard",
            "minecraft:prismarine_crystals",
            "minecraft:sea_lantern",
            "minecraft:sponge",
            "minecraft:wet_sponge"
          ],
          count: 1
        }
      ]
    }
  },
  {
    id: "b1_boss",
    index: 17,
    phase: 1,
    phaseStep: 3,
    phaseTotal: 3,
    chapter: 1,
    chapterStep: 3,
    isBoss: true,
    title: "BOSS 1/4: Guardián Anciano",
    shortDesc: "Derrota al Guardián Anciano",
    detailTip: "Usa puertas o bloques para crear aire bajo el agua.",
    icon: "textures/ui/icon_elder_guardian",
    check: {
      type: "kill_entity",
      entityId: "minecraft:elder_guardian"
    }
  },

  // ===================== BOSS 2/4: DRAGON DEL END (3 PASOS) =====================
  {
    id: "b2_blaze",
    index: 18,
    phase: 2,
    phaseStep: 1,
    phaseTotal: 3,
    chapter: 2,
    chapterStep: 1,
    isBoss: false,
    title: "Fortaleza del Nether",
    shortDesc: "Consigue 6 Varas de Blaze",
    detailTip: "Usa escudo y bloques en pasillos estrechos.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "Blaze", itemIds: ["minecraft:blaze_rod"], count: 6 }
      ]
    }
  },
  {
    id: "b2_eyes",
    index: 19,
    phase: 2,
    phaseStep: 2,
    phaseTotal: 3,
    chapter: 2,
    chapterStep: 2,
    isBoss: false,
    title: "Portal al End",
    shortDesc: "Fabrica 12 Ojos de Ender",
    detailTip: "Combina polvo de Blaze y perlas de Ender.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        { label: "Ojos", itemIds: ["minecraft:ender_eye"], count: 12 }
      ]
    }
  },
  {
    id: "b2_boss",
    index: 20,
    phase: 2,
    phaseStep: 3,
    phaseTotal: 3,
    chapter: 2,
    chapterStep: 3,
    isBoss: true,
    title: "BOSS 2/4: Dragón del End",
    shortDesc: "Derrota al Dragón del End",
    detailTip: "Rompe primero los cristales y lleva cubo de agua.",
    icon: "textures/ui/icon_ender_dragon",
    check: {
      type: "kill_entity",
      entityId: "minecraft:ender_dragon"
    }
  },

  // ===================== BOSS 3/4: EL WITHER (3 PASOS) =====================
  {
    id: "b3_summon",
    index: 21,
    phase: 3,
    phaseStep: 1,
    phaseTotal: 3,
    chapter: 3,
    chapterStep: 1,
    isBoss: false,
    title: "Invocación Maldita",
    shortDesc: "4 Almas y 3 Cráneos Wither",
    detailTip: "Arena/tierra de almas + cráneos de esqueleto Wither.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        {
          label: "Almas",
          itemIds: ["minecraft:soul_sand", "minecraft:soul_soil"],
          count: 4
        },
        {
          label: "Crán",
          itemIds: ["minecraft:wither_skeleton_skull"],
          count: 3
        }
      ]
    }
  },
  {
    id: "b3_netherite",
    index: 22,
    phase: 3,
    phaseStep: 2,
    phaseTotal: 3,
    chapter: 3,
    chapterStep: 2,
    isBoss: false,
    title: "Forja de Netherite",
    shortDesc: "1 pieza o lingote Netherite",
    detailTip: "El Wither de Bedrock es brutal: ve con Netherite.",
    icon: "textures/ui/icon_active",
    check: {
      type: "item_prefix",
      prefix: "minecraft:netherite_",
      excludeIds: [
        "minecraft:netherite_scrap",
        "minecraft:netherite_upgrade_smithing_template"
      ],
      label: "Neth",
      count: 1
    }
  },
  {
    id: "b3_boss",
    index: 23,
    phase: 3,
    phaseStep: 3,
    phaseTotal: 3,
    chapter: 3,
    chapterStep: 3,
    isBoss: true,
    title: "BOSS 3/4: El Wither",
    shortDesc: "Invoca y derrota al Wither",
    detailTip: "Lleva leche, manzanas doradas y pelea bajo tierra.",
    icon: "textures/ui/icon_wither",
    check: {
      type: "kill_entity",
      entityId: "minecraft:wither"
    }
  },

  // ===================== BOSS 4/4: EL WARDEN (3 PASOS) =====================
  {
    id: "b4_stealth",
    index: 24,
    phase: 4,
    phaseStep: 1,
    phaseTotal: 3,
    chapter: 4,
    chapterStep: 1,
    isBoss: false,
    title: "Equipo de Sigilo",
    shortDesc: "16 Lanas y 1 Manzana Dorada",
    detailTip: "La lana evita vibraciones en la Ciudad Antigua.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_mixed",
      requirements: [
        { label: "Lana", itemIds: ["minecraft:wool"], suffix: "_wool", count: 16 },
        {
          label: "ManzD",
          itemIds: [
            "minecraft:golden_apple",
            "minecraft:enchanted_golden_apple"
          ],
          count: 1
        }
      ]
    }
  },
  {
    id: "b4_sculk",
    index: 25,
    phase: 4,
    phaseStep: 2,
    phaseTotal: 3,
    chapter: 4,
    chapterStep: 2,
    isBoss: false,
    title: "Ciudad Antigua",
    shortDesc: "1 Eco, Cataliz. o Sensor",
    detailTip: "Explora el bioma Deep Dark bajo Y=-30.",
    icon: "textures/ui/icon_active",
    check: {
      type: "items_all",
      requirements: [
        {
          label: "Sculk",
          itemIds: [
            "minecraft:echo_shard",
            "minecraft:sculk_catalyst",
            "minecraft:sculk_sensor",
            "minecraft:calibrated_sculk_sensor",
            "minecraft:sculk_shrieker"
          ],
          count: 1
        }
      ]
    }
  },
  {
    id: "b4_boss",
    index: 26,
    phase: 4,
    phaseStep: 3,
    phaseTotal: 3,
    chapter: 4,
    chapterStep: 3,
    isBoss: true,
    title: "BOSS 4/4: El Warden",
    shortDesc: "Derrota al Warden",
    detailTip: "Última prueba Hardcore: mantén distancia y cura.",
    icon: "textures/ui/icon_warden",
    check: {
      type: "kill_entity",
      entityId: "minecraft:warden"
    }
  }
];

export const TOTAL_OBJECTIVES = OBJECTIVES.length;

export function getPhaseById(phaseId) {
  return PHASES.find((p) => p.id === phaseId) || PHASES[0];
}

export function getChapterById(chapterId) {
  return getPhaseById(chapterId);
}

export function getCurrentObjective(stepIndex) {
  const safeIndex = Math.max(0, Math.floor(Number(stepIndex) || 0));
  if (safeIndex >= OBJECTIVES.length) {
    return null;
  }
  return OBJECTIVES[safeIndex];
}

function aggregateItems(playersSnapshot) {
  const counts = new Map();
  for (const player of playersSnapshot || []) {
    const items = player.items || {};
    for (const [itemId, amount] of Object.entries(items)) {
      if (amount > 0) {
        counts.set(itemId, (counts.get(itemId) || 0) + amount);
      }
    }
  }
  return counts;
}

function countRequirement(countsMap, req) {
  const idSet = new Set(req.itemIds || []);
  let total = 0;
  for (const [id, amount] of countsMap.entries()) {
    if (idSet.has(id) || (req.suffix && id.endsWith(req.suffix))) {
      total += amount;
    }
  }
  return total;
}

function countByPrefix(countsMap, prefix, excludeIds = []) {
  const excluded = new Set(excludeIds);
  let total = 0;
  for (const [id, amount] of countsMap.entries()) {
    if (id.startsWith(prefix) && !excluded.has(id)) {
      total += amount;
    }
  }
  return total;
}

export function collectAuditableTargets() {
  const itemIds = [];
  const entityIds = [];
  const dimensionIds = [];

  for (const obj of OBJECTIVES) {
    const check = obj.check;
    if (check.requirements) {
      for (const req of check.requirements) {
        for (const id of req.itemIds || []) {
          itemIds.push({ step: obj.index + 1, id });
        }
      }
    }
    if (check.type === "kill_entity" && check.entityId) {
      entityIds.push({ step: obj.index + 1, id: check.entityId });
    }
    if (check.dimensionId) {
      dimensionIds.push({ step: obj.index + 1, id: check.dimensionId });
    }
  }

  return {
    itemIds,
    sampleSuffixIds: [
      { step: 5, id: "minecraft:bed" },
      { step: 25, id: "minecraft:white_wool" }
    ],
    samplePrefixIds: [
      { step: 23, id: "minecraft:netherite_ingot" },
      { step: 23, id: "minecraft:netherite_chestplate" }
    ],
    entityIds,
    dimensionIds
  };
}

export function evaluateObjectiveProgress(objective, playersSnapshot) {
  if (!objective) {
    return {
      completed: true,
      progressText: "4/4 Bosses derrotados",
      ratio: 1
    };
  }

  const players = Array.isArray(playersSnapshot) ? playersSnapshot : [];
  const check = objective.check;

  if (check.type === "items_all" || check.type === "items_mixed") {
    const counts = aggregateItems(players);
    const parts = [];
    let ratioSum = 0;
    let allDone = true;

    for (const req of check.requirements) {
      const current = countRequirement(counts, req);
      const capped = Math.min(current, req.count);
      const reqRatio = req.count > 0 ? capped / req.count : 1;
      ratioSum += reqRatio;
      if (current < req.count) {
        allDone = false;
      }
      parts.push(`${req.label} ${capped}/${req.count}`);
    }

    const ratio = check.requirements.length > 0 ? ratioSum / check.requirements.length : 1;
    return {
      completed: allDone,
      progressText: parts.join(" "),
      ratio: allDone ? 1 : ratio
    };
  }

  if (check.type === "item_prefix") {
    const counts = aggregateItems(players);
    const current = countByPrefix(counts, check.prefix, check.excludeIds);
    const capped = Math.min(current, check.count);
    const completed = current >= check.count;
    return {
      completed,
      progressText: `${check.label} ${capped}/${check.count}`,
      ratio: completed ? 1 : capped / check.count
    };
  }

  if (check.type === "dimension") {
    const inDim = players.some((p) => p.dimensionId === check.dimensionId);
    return {
      completed: inDim,
      progressText: inDim ? "En Nether 1/1" : "Ir a Nether 0/1",
      ratio: inDim ? 1 : 0
    };
  }

  if (check.type === "depth") {
    let lowestY = null;
    for (const p of players) {
      if (p.dimensionId === check.dimensionId && typeof p.y === "number") {
        if (lowestY === null || p.y < lowestY) {
          lowestY = Math.floor(p.y);
        }
      }
    }
    const reached = lowestY !== null && lowestY <= check.maxY;
    const progressText =
      lowestY === null
        ? `Meta Y<=${check.maxY}`
        : `Y=${lowestY} meta<=${check.maxY}`;
    let ratio = 0;
    if (reached) {
      ratio = 1;
    } else if (lowestY !== null) {
      ratio = Math.max(0, Math.min(0.95, (64 - lowestY) / (64 - check.maxY)));
    }
    return {
      completed: reached,
      progressText,
      ratio
    };
  }

  if (check.type === "kill_entity") {
    return {
      completed: false,
      progressText: "Derrota al Boss",
      ratio: 0
    };
  }

  return {
    completed: false,
    progressText: "En progreso",
    ratio: 0
  };
}

export function checkEntityKillForStep(stepIndex, entityTypeId) {
  const current = getCurrentObjective(stepIndex);
  if (!current || current.check.type !== "kill_entity") {
    return false;
  }
  return current.check.entityId === entityTypeId;
}

export function getPhasesSummary(stepIndex) {
  const safeIndex = Math.max(0, Math.floor(Number(stepIndex) || 0));
  return PHASES.map((phase) => {
    const indices = OBJECTIVES.filter((o) => o.phase === phase.id).map((o) => o.index);
    const startIdx = Math.min(...indices);
    const endIdx = Math.max(...indices);
    let status = "locked";
    if (safeIndex > endIdx) {
      status = "completed";
    } else if (safeIndex >= startIdx && safeIndex <= endIdx) {
      status = "active";
    }
    return {
      ...phase,
      startIndex: startIdx,
      endIndex: endIdx,
      status
    };
  });
}

export function getBossesSummary(stepIndex) {
  return getPhasesSummary(stepIndex).filter((p) => p.isBossPhase);
}

export function getVisibleObjectiveList(stepIndex) {
  const safeIndex = Math.max(0, Math.floor(Number(stepIndex) || 0));
  return OBJECTIVES.map((obj) => {
    if (obj.index < safeIndex) {
      return {
        index: obj.index,
        id: obj.id,
        phase: obj.phase,
        phaseStep: obj.phaseStep,
        phaseTotal: obj.phaseTotal,
        chapter: obj.chapter,
        chapterStep: obj.chapterStep,
        isBoss: obj.isBoss,
        status: "completed",
        title: obj.title,
        shortDesc: obj.shortDesc,
        detailTip: obj.detailTip,
        icon: "textures/ui/icon_check"
      };
    }
    if (obj.index === safeIndex) {
      return {
        index: obj.index,
        id: obj.id,
        phase: obj.phase,
        phaseStep: obj.phaseStep,
        phaseTotal: obj.phaseTotal,
        chapter: obj.chapter,
        chapterStep: obj.chapterStep,
        isBoss: obj.isBoss,
        status: "active",
        title: obj.title,
        shortDesc: obj.shortDesc,
        detailTip: obj.detailTip,
        icon: obj.icon
      };
    }
    return {
      index: obj.index,
      id: obj.id,
      phase: obj.phase,
      phaseStep: obj.phaseStep,
      phaseTotal: obj.phaseTotal,
      chapter: obj.chapter,
      chapterStep: obj.chapterStep,
      isBoss: obj.isBoss,
      status: "locked",
      title: obj.isBoss ? `BOSS ${obj.phase}/4: [Bloqueado]` : "Objetivo [Bloqueado]",
      shortDesc: "Completa el objetivo activo primero",
      detailTip: "Orden estricto 1 a 1.",
      icon: "textures/ui/icon_lock"
    };
  });
}
