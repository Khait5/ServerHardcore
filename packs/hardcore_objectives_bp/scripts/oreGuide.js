// Guía pura de distribución de minerales por coordenada Y y dimensión (Bedrock 1.21–1.26)
// y formateador de tiempo de juego activo. Sin imports de @minecraft/server.

export const GLYPHS = {
  COAL: "\uE000",
  COPPER: "\uE001",
  IRON: "\uE002",
  GOLD: "\uE003",
  LAPIS: "\uE004",
  REDSTONE: "\uE005",
  DIAMOND: "\uE006",
  EMERALD: "\uE007",
  QUARTZ: "\uE008",
  DEBRIS: "\uE009",
  SKULL: "\uE00A",
  CLOCK: "\uE00B"
};

export const ORE_RULES = {
  "minecraft:overworld": [
    { id: "coal", name: "Carbón", glyph: GLYPHS.COAL, minY: 0, maxY: 320 },
    { id: "copper", name: "Cobre", glyph: GLYPHS.COPPER, minY: -16, maxY: 112 },
    { id: "iron", name: "Hierro", glyph: GLYPHS.IRON, minY: -64, maxY: 320 },
    { id: "gold", name: "Oro", glyph: GLYPHS.GOLD, minY: -64, maxY: 32 },
    { id: "lapis", name: "Lapislázuli", glyph: GLYPHS.LAPIS, minY: -64, maxY: 64 },
    { id: "redstone", name: "Redstone", glyph: GLYPHS.REDSTONE, minY: -64, maxY: 15 },
    { id: "diamond", name: "Diamante", glyph: GLYPHS.DIAMOND, minY: -64, maxY: 16 },
    { id: "emerald", name: "Esmeralda", glyph: GLYPHS.EMERALD, minY: -16, maxY: 320 }
  ],
  "minecraft:nether": [
    { id: "quartz", name: "Cuarzo", glyph: GLYPHS.QUARTZ, minY: 10, maxY: 117 },
    { id: "nether_gold", name: "Oro", glyph: GLYPHS.GOLD, minY: 10, maxY: 117 },
    {
      id: "ancient_debris",
      name: "Escombros Antiguos",
      glyph: GLYPHS.DEBRIS,
      minY: 8,
      maxY: 119,
      sweetMinY: 8,
      sweetMaxY: 22
    }
  ]
};

export function getOresAtPosition(dimensionId, y) {
  const rules = ORE_RULES[dimensionId];
  if (!rules || typeof y !== "number" || Number.isNaN(y)) {
    return [];
  }
  const intY = Math.floor(y);
  return rules
    .filter((ore) => intY >= ore.minY && intY <= ore.maxY)
    .map((ore) => ({
      id: ore.id,
      name: ore.name,
      glyph: ore.glyph,
      isSweetSpot:
        typeof ore.sweetMinY === "number" &&
        typeof ore.sweetMaxY === "number" &&
        intY >= ore.sweetMinY &&
        intY <= ore.sweetMaxY
    }));
}

export function formatOreIconsLine(dimensionId, y) {
  const ores = getOresAtPosition(dimensionId, y);
  if (ores.length === 0) {
    return "§7Min: §8Ninguno";
  }
  const icons = ores.map((ore) => (ore.isSweetSpot ? `${ore.glyph}§6★§f` : ore.glyph)).join("");
  return `§7Min: §f${icons}`;
}

export function formatPlaytime(totalSeconds) {
  const sec = Math.max(0, Math.floor(Number(totalSeconds) || 0));
  if (sec < 3600) {
    const mins = Math.floor(sec / 60);
    const rem = sec % 60;
    return `${mins}m ${String(rem).padStart(2, "0")}s`;
  }
  const hours = Math.floor(sec / 3600);
  const mins = Math.floor((sec % 3600) / 60);
  return `${hours}h ${String(mins).padStart(2, "0")}m`;
}
