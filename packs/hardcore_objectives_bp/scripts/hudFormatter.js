// Formateador puro de textos para el Panel Superpuesto HUD (compact / expanded / hidden)
// Diseñado para caja de ancho fijo (<= 26 chars visibles por línea) sin desbordamiento.

import {
  OBJECTIVES,
  TOTAL_OBJECTIVES,
  getBossesSummary,
  getCurrentObjective,
  getPhaseById,
  getPhasesSummary,
  getVisibleObjectiveList
} from "./objectives.js";

export const HUD_TITLE_PREFIX = "hc_hud:";
export const HUD_MODES = ["compact", "expanded", "hidden"];

export const DOUBLE_SNEAK_MIN_TICKS = 2;
export const DOUBLE_SNEAK_MAX_TICKS = 10;
export const DOUBLE_SNEAK_COOLDOWN_TICKS = 10;

export function getNextHudMode(currentMode) {
  const idx = HUD_MODES.indexOf(currentMode);
  if (idx === -1) {
    return HUD_MODES[0];
  }
  return HUD_MODES[(idx + 1) % HUD_MODES.length];
}

export function detectDoubleSneak(state, currentTick) {
  const prevTick = typeof state?.lastPressTick === "number" ? state.lastPressTick : -999;
  const cooldownUntil = typeof state?.cooldownUntil === "number" ? state.cooldownUntil : -999;
  const tick = Number(currentTick) || 0;

  if (tick < cooldownUntil) {
    return {
      triggered: false,
      state: { lastPressTick: prevTick, cooldownUntil }
    };
  }

  const delta = tick - prevTick;
  if (delta >= DOUBLE_SNEAK_MIN_TICKS && delta <= DOUBLE_SNEAK_MAX_TICKS) {
    return {
      triggered: true,
      state: {
        lastPressTick: -999,
        cooldownUntil: tick + DOUBLE_SNEAK_COOLDOWN_TICKS
      }
    };
  }

  return {
    triggered: false,
    state: {
      lastPressTick: tick,
      cooldownUntil
    }
  };
}

export function wrapText(text, maxChars = 24) {
  const words = String(text || "").trim().split(/\s+/).filter(Boolean);
  if (words.length === 0) {
    return [];
  }
  const lines = [];
  let current = "";
  for (const word of words) {
    if (!current) {
      current = word;
    } else if (current.length + 1 + word.length <= maxChars) {
      current += ` ${word}`;
    } else {
      lines.push(current);
      current = word;
    }
  }
  if (current) {
    lines.push(current);
  }
  return lines;
}

export function buildProgressBar(ratio, length = 8) {
  const clamped = Math.max(0, Math.min(1, Number(ratio) || 0));
  const filled = Math.round(clamped * length);
  const empty = Math.max(0, length - filled);
  return `§a${"█".repeat(filled)}§8${"░".repeat(empty)}`;
}

export function formatDeathResetPayload(deadPlayerName, dayNumber = 1) {
  const safeName = String(deadPlayerName || "Un jugador").slice(0, 18);
  const safeDay = Math.max(1, Math.floor(Number(dayNumber) || 1));
  return [
    "§4§l☠ MUERTE HARDCORE",
    `§c${safeName}`,
    `§7Caído en el §6Día ${safeDay}`,
    "§eReiniciando mundo..."
  ].join("\n");
}

function getShortObjectiveTitle(obj) {
  return obj.isBoss ? obj.title.replace(/^BOSS \d+\/4:\s*/, "BOSS ") : obj.title;
}

export function formatHudPanelPayload(
  stepIndex,
  progressInfo,
  celebrationText = "",
  mode = "compact",
  dayNumber = 1
) {
  if (mode === "hidden") {
    return "";
  }

  const safeDay = Math.max(1, Math.floor(Number(dayNumber) || 1));

  if (celebrationText) {
    const out = ["§l§6✦ PASO COMPLETADO"];
    for (const cLine of wrapText(celebrationText, 24)) {
      out.push(`§f${cLine}`);
    }
    out.push(`§6Día ${safeDay} §8· §e${Math.min(stepIndex, TOTAL_OBJECTIVES)}/${TOTAL_OBJECTIVES}`);
    return out.join("\n");
  }

  const current = getCurrentObjective(stepIndex);

  if (mode === "expanded") {
    const phases = getPhasesSummary(stepIndex);
    const lines = [
      `§l§c❤ HARDCORE §8| §6Día ${safeDay}`,
      "§8────────────────────"
    ];

    for (const phase of phases) {
      let badge = "§8·";
      if (phase.status === "completed") badge = "§a✔";
      else if (phase.status === "active") badge = "§e►";
      const label = phase.isBossPhase ? `B${phase.id}: ${phase.shortName}` : "Base: Fundamentos";
      lines.push(`${badge} ${phase.colorCode}${label}`);
    }

    lines.push("§8────────────────────");

    if (!current) {
      lines.push("§l§6★ HARDCORE GANADO");
      lines.push(`§a4/4 Bosses · ${TOTAL_OBJECTIVES}/${TOTAL_OBJECTIVES}`);
      lines.push(`${buildProgressBar(1, 10)} §6OK`);
      lines.push(`§6Día ${safeDay} §8· §e2x Shift`);
      return lines.join("\n");
    }

    const phase = getPhaseById(current.phase);
    const phaseItems = getVisibleObjectiveList(stepIndex).filter(
      (item) => item.phase === current.phase
    );
    const header = phase.isBossPhase ? `B${phase.id}: ${phase.shortName}` : "Fase Base";
    lines.push(`§e${header} §8[${current.phaseStep}/${current.phaseTotal}]`);

    // Compactar completados previos cuando la fase es larga (ej. Fundamentos)
    const doneItems = phaseItems.filter((x) => x.status === "completed");
    if (phaseItems.length > 4 && doneItems.length > 0) {
      const firstNum = doneItems[0].index + 1;
      const lastNum = doneItems[doneItems.length - 1].index + 1;
      const span = firstNum === lastNum ? `${firstNum}` : `${firstNum}-${lastNum}`;
      lines.push(`§a✔ ${span} completados`);
    }

    for (const item of phaseItems) {
      if (item.status === "completed") {
        if (phaseItems.length <= 4) {
          lines.push(`§a✔ ${item.index + 1}. §7${getShortObjectiveTitle(item)}`);
        }
      } else if (item.status === "active") {
        const icon = item.isBoss ? "§c⚔" : "§e►";
        lines.push(`${icon} §f§l${item.index + 1}. ${getShortObjectiveTitle(item)}`);
        for (const descLine of wrapText(item.shortDesc, 24)) {
          lines.push(`  §7${descLine}`);
        }
        const rawProg = progressInfo?.progressText || "";
        const bar = buildProgressBar(progressInfo?.ratio ?? 0, 8);
        if (rawProg && rawProg.length <= 14) {
          lines.push(`  ${bar} §e${rawProg}`);
        } else {
          lines.push(`  ${bar}`);
          if (rawProg) {
            for (const pLine of wrapText(rawProg, 24)) {
              lines.push(`  §e${pLine}`);
            }
          }
        }
        const tipLines = wrapText(`Tip: ${item.detailTip}`, 24);
        tipLines.forEach((tipLine, idx) => {
          lines.push(
            idx === 0 ? `  §8Tip: §7${tipLine.slice(5)}` : `  §7${tipLine}`
          );
        });
      } else if (phaseItems.length <= 4 || item.index === current.index + 1) {
        lines.push(`§8${item.index + 1}. [Bloqueado]`);
      }
    }

    lines.push(`§6Día ${safeDay} §8· ${current.index + 1}/${TOTAL_OBJECTIVES} · §e2x Shift`);
    return lines.join("\n");
  }

  // Modo compacto por defecto (ultracompacto, 4-6 líneas máx.)
  if (!current) {
    return [
      "§l§6★ HARDCORE GANADO",
      "§a4/4 Bosses derrotados",
      `§6Día ${safeDay} §8· ${TOTAL_OBJECTIVES}/${TOTAL_OBJECTIVES} · 2x Shift`
    ].join("\n");
  }

  const phase = getPhaseById(current.phase);
  const bar = buildProgressBar(progressInfo?.ratio ?? 0, 8);
  const rawProgressText = progressInfo?.progressText || "En progreso";
  const progressText =
    current.isBoss && rawProgressText.length > 16 ? "Derrota al Boss" : rawProgressText;
  const prefix = current.isBoss ? "§c§l⚔ " : "§f§l> ";
  const headerTag = phase.isBossPhase
    ? `§eB${phase.id}/4 ${phase.colorCode}${phase.shortName}`
    : `§eFASE BASE`;

  const compactLines = [
    `§c❤ ${headerTag} §8[${current.phaseStep}/${current.phaseTotal}]`,
    `${prefix}${getShortObjectiveTitle(current)}`
  ];

  if (progressText.length <= 16) {
    compactLines.push(`${bar} §e${progressText}`);
  } else {
    compactLines.push(bar);
    for (const pLine of wrapText(progressText, 24)) {
      compactLines.push(`§e${pLine}`);
    }
  }

  compactLines.push(`§6Día ${safeDay} §8· ${current.index + 1}/${TOTAL_OBJECTIVES} · 2x Shift`);
  return compactLines.join("\n");
}

export function formatHudTitleCommand(
  stepIndex,
  progressInfo,
  celebrationText = "",
  mode = "compact",
  dayNumber = 1
) {
  return `${HUD_TITLE_PREFIX}${formatHudPanelPayload(stepIndex, progressInfo, celebrationText, mode, dayNumber)}`;
}

export function formatActionBarText(stepIndex, progressInfo) {
  const current = getCurrentObjective(stepIndex);
  if (!current) {
    return "§6★ §lHARDCORE GANADO §r§a4/4 Bosses";
  }
  const bar = buildProgressBar(progressInfo?.ratio ?? 0, 8);
  const prefix = current.isBoss ? "§c⚔" : "§e►";
  return `${prefix} §f${getShortObjectiveTitle(current)} §8| ${bar} §7${progressInfo?.progressText || ""}`;
}

export function formatMenuBody(stepIndex, progressInfo) {
  return formatHudPanelPayload(stepIndex, progressInfo, "", "expanded");
}

export function formatBossesSummaryBody(stepIndex) {
  const summary = getBossesSummary(stepIndex);
  const lines = [
    "§l§eCadena de los 4 Bosses (orden estricto):",
    ""
  ];
  for (const boss of summary) {
    let badge = "§8[Bloqueado]";
    if (boss.status === "completed") badge = "§a✔ Derrotado";
    else if (boss.status === "active") badge = "§e► En curso";
    lines.push(`${badge} §f— B${boss.id}/4: ${boss.colorCode}${boss.name} §8(${boss.location})`);
  }
  lines.push("");
  lines.push(`§7Total: ${OBJECTIVES.length} objetivos en orden estricto 1 a 1.`);
  return lines.join("\n");
}
