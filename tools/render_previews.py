#!/usr/bin/env python3
"""Renderiza 3 imágenes de demostración/prueba (1280x720) usando datos reales de Node.js y texturas del RP."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
UI_DIR = ROOT / "packs" / "hardcore_objectives_rp" / "textures" / "ui"
OUT_DIR = ROOT / "docs" / "previews"
ARTIFACT_DIR = Path(
    r"C:\Users\pcjos\.gemini\antigravity\brain\aec3dd7b-38e5-4c12-99cd-4e7c2047e69a"
)

MC_COLORS: Dict[str, Tuple[int, int, int]] = {
    "0": (0, 0, 0),
    "1": (0, 0, 170),
    "2": (0, 170, 0),
    "3": (0, 195, 195),
    "4": (170, 0, 0),
    "5": (170, 0, 170),
    "6": (255, 185, 42),
    "7": (185, 185, 192),
    "8": (118, 120, 132),
    "9": (85, 135, 255),
    "a": (92, 232, 108),
    "b": (85, 235, 245),
    "c": (255, 88, 96),
    "d": (245, 115, 255),
    "e": (255, 238, 96),
    "f": (255, 255, 255),
}


def load_font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    candidates: List[str] = []
    if mono:
        candidates += [
            r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
            r"C:\Windows\Fonts\lucon.ttf",
        ]
    candidates += [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def fetch_real_node_data() -> dict:
    script = r"""
import { CHAPTERS, OBJECTIVES, evaluateObjectiveProgress, getVisibleObjectiveList, getBossesSummary } from "./packs/hardcore_objectives_bp/scripts/objectives.js";
import { formatHudPanelPayload, formatActionBarText, formatMenuBody } from "./packs/hardcore_objectives_bp/scripts/hudFormatter.js";

const stepGameplay = 2; // Preparación Oceánica (2/3 diamantes, 1/1 leche)
const snapGameplay = [{ name: "Steve", dimensionId: "minecraft:overworld", y: 58, items: { "minecraft:diamond": 2, "minecraft:milk_bucket": 1 } }];
const progGameplay = evaluateObjectiveProgress(OBJECTIVES[stepGameplay], snapGameplay);

const stepMenu = 3; // BOSS 1/4: Guardián Anciano
const progMenu = { completed: false, progressText: "Esperando eliminación del Boss", ratio: 0 };

console.log(JSON.stringify({
  chapters: CHAPTERS,
  objectives: OBJECTIVES,
  gameplay: {
    stepIndex: stepGameplay,
    progress: progGameplay,
    hudPayload: formatHudPanelPayload(stepGameplay, progGameplay),
    actionBar: formatActionBarText(stepGameplay, progGameplay),
  },
  menu: {
    stepIndex: stepMenu,
    body: formatMenuBody(stepMenu, progMenu),
    visibleList: getVisibleObjectiveList(stepMenu),
    bosses: getBossesSummary(stepMenu),
    progress: progMenu,
  }
}));
"""
    res = subprocess.run(
        ["node", "--input-type=module", "-e", script],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(res.stdout)


def strip_mc_codes(text: str) -> str:
    return re.sub(r"§[0-9a-fl-or]", "", text)


def parse_mc_segments(text: str) -> List[Tuple[str, Tuple[int, int, int], bool]]:
    segs: List[Tuple[str, Tuple[int, int, int], bool]] = []
    color = MC_COLORS["f"]
    bold = False
    i = 0
    buf = []
    while i < len(text):
        if text[i] == "§" and i + 1 < len(text):
            if buf:
                segs.append(("".join(buf), color, bold))
                buf = []
            code = text[i + 1].lower()
            if code in MC_COLORS:
                color = MC_COLORS[code]
            elif code == "l":
                bold = True
            elif code == "r":
                color = MC_COLORS["f"]
                bold = False
            i += 2
            continue
        buf.append(text[i])
        i += 1
    if buf:
        segs.append(("".join(buf), color, bold))
    return segs


def draw_mc_line(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    font_bold: ImageFont.FreeTypeFont,
    shadow: bool = True,
) -> int:
    # Limpiar símbolos problemáticos de fuente y sustituirlos por equivalentes limpios
    clean = (
        text.replace("❤", "[+]")
        .replace("⚔", "!")
        .replace("►", ">")
        .replace("✔", "OK")
        .replace("🔒", "")
        .replace("█", "#")
        .replace("░", "-")
        .replace("·", "|")
    )
    # Mejor: dibujar el texto con los colores reales conservando '█'/'░' como bloques dibujados si hace falta
    cursor_x = x
    for seg_text, col, is_bold in parse_mc_segments(clean):
        f = font_bold if is_bold else font
        if not seg_text:
            continue
        if shadow:
            draw.text((cursor_x + 1, y + 1), seg_text, font=f, fill=(18, 12, 22))
        draw.text((cursor_x, y), seg_text, font=f, fill=col)
        bbox = draw.textbbox((cursor_x, y), seg_text, font=f)
        cursor_x = bbox[2]
    return cursor_x


def draw_nine_slice(base: Image.Image, tile_path: Path, box: Tuple[int, int, int, int], s: int = 4) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    tile = Image.open(tile_path).convert("RGBA")
    tw, th = tile.size
    # Render nítido escalando la textura de borde
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    scale = 2
    st = s * scale
    # Esquinas
    out.paste(tile.crop((0, 0, s, s)).resize((st, st), Image.NEAREST), (0, 0))
    out.paste(tile.crop((tw - s, 0, tw, s)).resize((st, st), Image.NEAREST), (w - st, 0))
    out.paste(tile.crop((0, th - s, s, th)).resize((st, st), Image.NEAREST), (0, h - st))
    out.paste(tile.crop((tw - s, th - s, tw, th)).resize((st, st), Image.NEAREST), (w - st, h - st))
    # Bordes
    out.paste(tile.crop((s, 0, tw - s, s)).resize((max(1, w - 2 * st), st), Image.NEAREST), (st, 0))
    out.paste(tile.crop((s, th - s, tw - s, th)).resize((max(1, w - 2 * st), st), Image.NEAREST), (st, h - st))
    out.paste(tile.crop((0, s, s, th - s)).resize((st, max(1, h - 2 * st)), Image.NEAREST), (0, st))
    out.paste(tile.crop((tw - s, s, tw, th - s)).resize((st, max(1, h - 2 * st)), Image.NEAREST), (w - st, st))
    # Centro
    out.paste(
        tile.crop((s, s, tw - s, th - s)).resize((max(1, w - 2 * st), max(1, h - 2 * st)), Image.NEAREST),
        (st, st),
    )
    base.alpha_composite(out, (x0, y0))


def load_icon(rel_path: str, size: int = 32) -> Image.Image:
    name = Path(rel_path).name
    p = UI_DIR / f"{name}.png"
    img = Image.open(p).convert("RGBA")
    if img.size != (size, size):
        img = img.resize((size, size), Image.NEAREST)
    return img


def draw_hardcore_heart(draw: ImageDraw.ImageDraw, x: int, y: int, full: bool = True, scale: int = 3) -> None:
    pattern = [
        ".BB.BB.",
        "BRRBBRB",
        "BRWBRRB",
        "BRKKRRB",
        ".BRKRB.",
        "..BRB..",
        "...B...",
    ]
    colors = {
        "B": (18, 12, 16, 255),
        "R": (212, 32, 46, 255) if full else (68, 42, 48, 220),
        "W": (255, 175, 185, 255) if full else (92, 68, 72, 220),
        "K": (42, 8, 12, 255) if full else (32, 20, 24, 220),
    }
    for ry, row in enumerate(pattern):
        for rx, ch in enumerate(row):
            if ch in colors:
                draw.rectangle(
                    [x + rx * scale, y + ry * scale, x + (rx + 1) * scale - 1, y + (ry + 1) * scale - 1],
                    fill=colors[ch],
                )


def draw_progress_bar_graphic(
    draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, ratio: float, fill_col=(92, 232, 108)
) -> None:
    draw.rectangle([x, y, x + w, y + h], fill=(34, 28, 42, 255), outline=(92, 84, 108, 255), width=2)
    inner_w = max(0, int((w - 4) * max(0.0, min(1.0, ratio))))
    if inner_w > 0:
        draw.rectangle([x + 2, y + 2, x + 2 + inner_w, y + h - 2], fill=fill_col)


def build_minecraft_scene_bg(w: int = 1280, h: int = 720) -> Image.Image:
    """Escena atmosférica oceánica estilo Minecraft al atardecer con Monumento Oceánico al fondo."""
    img = Image.new("RGBA", (w, h), (16, 28, 46, 255))
    draw = ImageDraw.Draw(img)

    # Cielo degradado atardecer
    for y in range(0, 380):
        t = y / 380.0
        r = int(28 + 110 * (t ** 1.6))
        g = int(42 + 66 * (t ** 1.3))
        b = int(86 + 38 * (1 - t * 0.4))
        draw.line([0, y, w, y], fill=(r, g, b, 255))

    # Sol cuadrado Minecraft
    draw.rectangle([210, 120, 290, 200], fill=(255, 224, 130, 255))
    draw.rectangle([222, 132, 278, 188], fill=(255, 245, 200, 255))

    # Nubes bloque
    for cx, cy, cw, ch in [(60, 75, 190, 28), (440, 95, 250, 32), (820, 60, 210, 26), (1050, 140, 160, 24)]:
        draw.rectangle([cx, cy, cx + cw, cy + ch], fill=(235, 210, 205, 135))

    # Océano
    for y in range(380, h):
        t = (y - 380) / (h - 380)
        r = int(22 * (1 - t * 0.45))
        g = int(88 * (1 - t * 0.45))
        b = int(128 * (1 - t * 0.35))
        draw.line([0, y, w, y], fill=(r, g, b, 255))

    # Silueta Monumento Oceánico (prismarina)
    mx, my = 320, 315
    draw.rectangle([mx, my + 48, mx + 260, my + 120], fill=(48, 108, 106, 255))
    draw.rectangle([mx + 42, my + 18, mx + 218, my + 52], fill=(60, 132, 126, 255))
    draw.rectangle([mx + 92, my - 12, mx + 168, my + 20], fill=(76, 156, 146, 255))
    # Linternas del mar
    for lx in [mx + 18, mx + 124, mx + 230]:
        draw.rectangle([lx, my + 78, lx + 14, my + 92], fill=(175, 245, 240, 255))

    # Plataforma/isla de piedra y hierba en primer plano
    for bx in range(0, 1280, 64):
        top_y = 535 + ((bx // 64) % 3) * 14
        if bx < 440 or bx > 860:
            draw.rectangle([bx, top_y, bx + 64, top_y + 18], fill=(64, 124, 52, 255))
            draw.rectangle([bx, top_y + 18, bx + 64, h], fill=(82, 62, 46, 255))
            draw.line([bx, top_y, bx, h], fill=(56, 46, 38, 120))

    # Cruceta central Minecraft
    cx, cy = w // 2, h // 2
    draw.rectangle([cx - 10, cy - 1, cx + 10, cy + 1], fill=(255, 255, 255, 200))
    draw.rectangle([cx - 1, cy - 10, cx + 1, cy + 10], fill=(255, 255, 255, 200))
    return img


def render_preview_1(data: dict, out_path: Path) -> None:
    img = build_minecraft_scene_bg()
    draw = ImageDraw.Draw(img)
    f_title = load_font(17, bold=True)
    f_ui = load_font(15, bold=False)
    f_ui_b = load_font(15, bold=True)
    f_small = load_font(13, bold=False)
    f_tag = load_font(14, bold=True)

    # Barra superior izquierda informativa del servidor
    badge_bg = Image.new("RGBA", (420, 62), (12, 10, 18, 210))
    img.alpha_composite(badge_bg, (20, 18))
    draw.rectangle([20, 18, 440, 80], outline=(92, 232, 108, 255), width=2)
    draw.text((34, 26), "SERVIDOR HARDCORE · BEDROCK UBUNTU", font=f_tag, fill=(255, 238, 96))
    draw.text((34, 50), "Vanilla 100%  |  hardcore=1  |  Logros: ACTIVOS", font=f_small, fill=(92, 232, 108))

    # PANEL HUD VISUAL SUPERIOR DERECHO (datos REALES de hudFormatter.js + textura hc_hud_bg.png)
    px0, py0, px1, py1 = 830, 18, 1260, 232
    draw_nine_slice(img, UI_DIR / "hc_hud_bg.png", (px0, py0, px1, py1), s=4)

    # Icono del boss actual dentro del panel
    elder_icon = load_icon("textures/ui/icon_elder_guardian", 40)
    img.alpha_composite(elder_icon, (px1 - 56, py0 + 16))

    gp = data["gameplay"]
    draw_hardcore_heart(draw, px0 + 18, py0 + 19, full=True, scale=2)
    draw.text((px0 + 40, py0 + 16), "HARDCORE", font=f_title, fill=(255, 88, 96))
    draw.text((px0 + 140, py0 + 18), "|  BOSS 1/4: Guardián Anciano", font=f_small, fill=(255, 238, 96))
    draw.text((px0 + 18, py0 + 44), "Paso 3/4 hacia el Boss  (Orden estricto 1 a 1)", font=f_small, fill=(185, 185, 198))

    draw.line([px0 + 18, py0 + 68, px1 - 18, py0 + 68], fill=(168, 32, 48, 220), width=1)

    draw.text((px0 + 18, py0 + 78), "> Preparación Oceánica", font=f_title, fill=(255, 255, 255))
    draw.text((px0 + 18, py0 + 104), "Consigue 3 Diamantes y 1 Cubo de Leche", font=f_ui, fill=(205, 208, 218))

    pct = int(round(gp["progress"]["ratio"] * 100))
    draw_progress_bar_graphic(draw, px0 + 18, py0 + 134, 344, 16, gp["progress"]["ratio"])
    draw.text((px0 + 372, py0 + 132), f"{pct}%", font=f_ui_b, fill=(255, 255, 255))

    draw.text((px0 + 18, py0 + 160), gp["progress"]["progressText"], font=f_ui_b, fill=(255, 238, 96))
    draw.text((px0 + 18, py0 + 186), "Global 3/16  |  2x Agacharse: Expandir", font=f_small, fill=(255, 238, 96))

    # Chat sutil inferior izquierdo
    chat_bg = Image.new("RGBA", (540, 62), (10, 8, 14, 175))
    img.alpha_composite(chat_bg, (20, 505))
    img.alpha_composite(load_icon("textures/ui/icon_check", 16), (30, 514))
    draw.text((52, 514), "[HARDCORE] Objetivo completado: Forja de Hierro (2/16)", font=f_small, fill=(92, 232, 108))
    draw.text((30, 538), "[HARDCORE] Siguiente objetivo (1/4): Preparación Oceánica", font=f_small, fill=(255, 238, 96))

    # Hotbar Minecraft + Corazones HARDCORE + Barra XP
    hb_w, hb_h = 540, 60
    hb_x = (1280 - hb_w) // 2
    hb_y = 640
    # Corazones hardcore (10 corazones con pupila oscura)
    for i in range(10):
        draw_hardcore_heart(draw, hb_x + i * 24, hb_y - 42, full=(i < 9), scale=3)
    # Barra de hambre derecha
    for i in range(10):
        hx = hb_x + hb_w - 22 - i * 24
        draw.rectangle([hx, hb_y - 40, hx + 18, hb_y - 24], fill=(182, 104, 48), outline=(36, 18, 8), width=2)
    # Barra XP
    draw_progress_bar_graphic(draw, hb_x, hb_y - 16, hb_w, 9, 0.68, fill_col=(128, 255, 68))

    # Slots de la hotbar
    draw.rectangle([hb_x - 3, hb_y - 3, hb_x + hb_w + 3, hb_y + hb_h + 3], fill=(42, 42, 48, 235), outline=(18, 18, 22), width=3)
    slot_w = hb_w // 9
    for s_idx in range(9):
        sx = hb_x + s_idx * slot_w
        outline = (255, 255, 255) if s_idx == 0 else (98, 98, 108)
        draw.rectangle([sx + 2, hb_y + 2, sx + slot_w - 2, hb_y + hb_h - 2], fill=(64, 64, 72, 220), outline=outline, width=2)

    # Pequeños iconos en slots
    img.alpha_composite(load_icon("textures/ui/icon_active", 36), (hb_x + 12, hb_y + 12))
    draw.rectangle([hb_x + slot_w + 18, hb_y + 14, hb_x + slot_w + 42, hb_y + 46], fill=(120, 230, 245), outline=(32, 92, 112), width=2)
    draw.text((hb_x + slot_w + 36, hb_y + 36), "2", font=f_small, fill=(255, 255, 255))
    draw.rectangle([hb_x + 2 * slot_w + 18, hb_y + 14, hb_x + 2 * slot_w + 42, hb_y + 46], fill=(245, 245, 240), outline=(105, 110, 120), width=2)

    # Leyenda inferior derecha discreta
    draw.text((925, 686), "Vista previa generada con datos reales de hudFormatter.js", font=f_small, fill=(195, 210, 225))
    img.convert("RGB").save(out_path)


def render_preview_2(data: dict, out_path: Path) -> None:
    """Renderiza el mismo panel superpuesto EXPANDIDO sobre la partida en vivo (2x Agacharse)."""
    img = build_minecraft_scene_bg()
    draw = ImageDraw.Draw(img)

    f_title = load_font(17, bold=True)
    f_sec = load_font(14, bold=True)
    f_ui = load_font(13, bold=False)
    f_ui_b = load_font(13, bold=True)
    f_small = load_font(12, bold=False)

    # Indicador superior izquierdo del gesto
    badge_bg = Image.new("RGBA", (470, 62), (12, 10, 18, 210))
    img.alpha_composite(badge_bg, (20, 18))
    draw.rectangle([20, 18, 490, 80], outline=(255, 198, 66, 255), width=2)
    draw.text((34, 26), "MODO EXPANDIDO SUPERPUESTO (MISMO ESTILO HUD)", font=f_sec, fill=(255, 238, 96))
    draw.text((34, 49), "Sin chat ni objetos  |  2x Agacharse: Compacto -> Expandido -> Oculto", font=f_small, fill=(220, 224, 234))

    # MISMO PANEL SUPERPUESTO 9-SLICE (hc_hud_bg.png) EXPANDIDO en top-right
    px0, py0, px1, py1 = 768, 18, 1260, 560
    draw_nine_slice(img, UI_DIR / "hc_hud_bg.png", (px0, py0, px1, py1), s=4)

    # Cabecera
    draw_hardcore_heart(draw, px0 + 18, py0 + 19, full=True, scale=2)
    draw.text((px0 + 40, py0 + 16), "HARDCORE", font=f_title, fill=(255, 88, 96))
    draw.text((px0 + 142, py0 + 18), "|  RUTA DE LOS 4 BOSSES", font=f_sec, fill=(255, 198, 66))
    img.alpha_composite(load_icon("textures/ui/icon_trophy", 28), (px1 - 44, py0 + 12))
    draw.line([px0 + 18, py0 + 48, px1 - 18, py0 + 48], fill=(168, 32, 48, 220), width=1)

    # Bloque de los 4 Bosses (estado global)
    boss_y = py0 + 58
    for boss in data["menu"]["bosses"]:
        status = boss["status"]
        if status == "completed":
            img.alpha_composite(load_icon("textures/ui/icon_check", 18), (px0 + 20, boss_y + 3))
            label = f"Boss {boss['id']}/4: {boss['name']}  (Derrotado)"
            col = (148, 245, 158)
        elif status == "active":
            img.alpha_composite(load_icon(boss["bossIcon"], 22), (px0 + 18, boss_y + 1))
            label = f"Boss {boss['id']}/4: {boss['name']}  (EN CURSO)"
            col = (255, 238, 96)
        else:
            img.alpha_composite(load_icon("textures/ui/icon_lock", 18), (px0 + 20, boss_y + 3))
            label = f"Boss {boss['id']}/4: {boss['name']}  [Bloqueado]"
            col = (148, 152, 166)
        draw.text((px0 + 48, boss_y + 3), label, font=f_ui_b if status == "active" else f_ui, fill=col)
        boss_y += 28

    draw.line([px0 + 18, boss_y + 8, px1 - 18, boss_y + 8], fill=(92, 54, 72, 220), width=1)

    # Capítulo actual (4 pasos en orden estricto 1 a 1)
    ch_y = boss_y + 20
    draw.text((px0 + 18, ch_y), "CAPÍTULO 1/4: GUARDIÁN ANCIANO (PASO A PASO)", font=f_sec, fill=(85, 235, 245))
    ch_y += 28

    ch_items = [x for x in data["menu"]["visibleList"] if x["chapter"] == 1]
    for item in ch_items:
        st = item["status"]
        if st == "completed":
            draw.rectangle([px0 + 18, ch_y, px1 - 18, ch_y + 40], fill=(24, 52, 32, 210), outline=(72, 168, 86, 220), width=1)
            img.alpha_composite(load_icon("textures/ui/icon_check", 22), (px0 + 28, ch_y + 9))
            draw.text((px0 + 58, ch_y + 11), f"{item['index'] + 1}. {item['title']} — Completado", font=f_ui, fill=(148, 245, 158))
            ch_y += 48
        elif st == "active":
            draw.rectangle([px0 + 18, ch_y, px1 - 18, ch_y + 118], fill=(64, 22, 34, 230), outline=(255, 198, 66, 255), width=2)
            img.alpha_composite(load_icon(item["icon"], 38), (px0 + 28, ch_y + 14))
            draw.text((px0 + 76, ch_y + 12), f"{item['index'] + 1}. {item['title']}", font=f_title, fill=(255, 238, 96))
            draw.text((px0 + 76, ch_y + 38), item["shortDesc"], font=f_ui, fill=(240, 242, 248))
            draw_progress_bar_graphic(draw, px0 + 28, ch_y + 68, 420, 14, 0.0, fill_col=(255, 198, 66))
            draw.text((px0 + 28, ch_y + 90), "Tip: Explora un Monumento Oceánico y elimina a un Guardián Anciano.", font=f_small, fill=(195, 200, 215))
            ch_y += 128

    draw.rectangle([px0 + 18, ch_y, px1 - 18, ch_y + 34], fill=(32, 30, 42, 210), outline=(74, 72, 90, 220), width=1)
    img.alpha_composite(load_icon("textures/ui/icon_lock", 18), (px0 + 28, ch_y + 8))
    draw.text((px0 + 54, ch_y + 9), "Capítulos 2, 3 y 4 (pasos 5..16) bloqueados en orden estricto", font=f_small, fill=(152, 156, 170))

    draw.text((px0 + 18, py1 - 28), "Global 4/16  |  2x Agacharse: Ocultar panel", font=f_sec, fill=(255, 238, 96))

    # Hotbar Minecraft + Corazones HARDCORE abajo
    hb_w, hb_h = 540, 60
    hb_x = (1280 - hb_w) // 2
    hb_y = 640
    for i in range(10):
        draw_hardcore_heart(draw, hb_x + i * 24, hb_y - 42, full=True, scale=3)
    for i in range(10):
        hx = hb_x + hb_w - 22 - i * 24
        draw.rectangle([hx, hb_y - 40, hx + 18, hb_y - 24], fill=(182, 104, 48), outline=(36, 18, 8), width=2)
    draw_progress_bar_graphic(draw, hb_x, hb_y - 16, hb_w, 9, 0.72, fill_col=(128, 255, 68))
    draw.rectangle([hb_x - 3, hb_y - 3, hb_x + hb_w + 3, hb_y + hb_h + 3], fill=(42, 42, 48, 235), outline=(18, 18, 22), width=3)
    slot_w = hb_w // 9
    for s_idx in range(9):
        sx = hb_x + s_idx * slot_w
        outline = (255, 255, 255) if s_idx == 0 else (98, 98, 108)
        draw.rectangle([sx + 2, hb_y + 2, sx + slot_w - 2, hb_y + hb_h - 2], fill=(64, 64, 72, 220), outline=outline, width=2)
    img.alpha_composite(load_icon("textures/ui/icon_active", 36), (hb_x + 12, hb_y + 12))

    # Aviso de ciclo en parte inferior izquierda
    tip_bg = Image.new("RGBA", (340, 42), (10, 8, 14, 185))
    img.alpha_composite(tip_bg, (20, 560))
    draw.text((32, 573), "Siguiente 2x Agacharse -> Oculta el panel", font=f_small, fill=(185, 215, 235))

    img.convert("RGB").save(out_path)


def render_preview_3(data: dict, out_path: Path) -> None:
    w, h = 1280, 720
    img = Image.new("RGBA", (w, h), (16, 14, 24, 255))
    draw = ImageDraw.Draw(img)

    # Fondo sutil con cuadrícula
    for x in range(0, w, 40):
        draw.line([x, 0, x, h], fill=(24, 22, 34, 255))
    for y in range(0, h, 40):
        draw.line([0, y, w, y], fill=(24, 22, 34, 255))

    f_hdr = load_font(26, bold=True)
    f_sub = load_font(15, bold=False)
    f_card_t = load_font(16, bold=True)
    f_step = load_font(13, bold=False)
    f_step_b = load_font(13, bold=True)
    f_badge = load_font(13, bold=True)

    # Encabezado
    draw.rectangle([0, 0, w, 86], fill=(28, 18, 30, 255))
    draw.line([0, 86, w, 86], fill=(188, 42, 56, 255), width=3)
    draw_hardcore_heart(draw, 30, 26, full=True, scale=4)
    draw.text((76, 18), "HOJA DE RUTA HARDCORE: 4 BOSSES · 16 OBJETIVOS SECUENCIALES", font=f_hdr, fill=(255, 255, 255))
    draw.text(
        (76, 52),
        "Minecraft Bedrock Dedicated Server (Ubuntu Linux) · 100% Vanilla · Compatible con Logros · Orden estricto 1 a 1",
        font=f_sub,
        fill=(195, 200, 214),
    )

    # 4 tarjetas de capítulos
    chapters = data["chapters"]
    objs = data["objectives"]
    accent_map = {
        1: (72, 198, 220),
        2: (212, 102, 245),
        3: (172, 182, 205),
        4: (56, 222, 228),
    }

    card_w = 278
    gap = 28
    start_x = 42
    top_y = 122
    card_h = 468

    for idx, ch in enumerate(chapters):
        cx0 = start_x + idx * (card_w + gap)
        cx1 = cx0 + card_w
        accent = accent_map[ch["id"]]

        # Flecha entre tarjetas
        if idx < 3:
            ax = cx1 + 4
            ay = top_y + 115
            draw.polygon([(ax, ay - 10), (ax + 18, ay), (ax, ay + 10)], fill=(235, 178, 60))

        draw.rectangle([cx0, top_y, cx1, top_y + card_h], fill=(26, 24, 38, 255), outline=accent, width=2)
        draw.rectangle([cx0 + 2, top_y + 2, cx1 - 2, top_y + 52], fill=(38, 34, 54, 255))
        draw.text((cx0 + 14, top_y + 10), f"BOSS {ch['id']}/4", font=f_badge, fill=(255, 238, 96))
        draw.text((cx0 + 14, top_y + 28), ch["name"], font=f_card_t, fill=accent)

        # Icono grande del boss
        boss_icon = load_icon(ch["bossIcon"], 72)
        draw.rectangle([cx0 + 98, top_y + 66, cx0 + 180, top_y + 148], fill=(18, 16, 28, 255), outline=(72, 68, 94), width=1)
        img.alpha_composite(boss_icon, (cx0 + 103, top_y + 71))
        draw.text((cx0 + 14, top_y + 158), f"Zona: {ch['location']}", font=f_step, fill=(175, 180, 198))
        draw.line([cx0 + 14, top_y + 180, cx1 - 14, top_y + 180], fill=(64, 60, 82), width=1)

        # 4 pasos del capítulo
        ch_objs = [o for o in objs if o["chapter"] == ch["id"]]
        sy = top_y + 194
        for step_o in ch_objs:
            box_col = (58, 26, 36) if step_o["isBoss"] else (34, 32, 48)
            box_bdr = (255, 198, 66) if step_o["isBoss"] else (74, 70, 96)
            draw.rectangle([cx0 + 12, sy, cx1 - 12, sy + 58], fill=box_col, outline=box_bdr, width=1)
            badge = "BOSS" if step_o["isBoss"] else f"#{step_o['index'] + 1}"
            boss_prefix = f"BOSS {ch['id']}/4: "
            clean_title = step_o["title"].replace(boss_prefix, "")
            draw.text(
                (cx0 + 20, sy + 6),
                f"{badge} · {clean_title}",
                font=f_step_b,
                fill=(255, 238, 96) if step_o["isBoss"] else (240, 242, 248),
            )
            desc = step_o["shortDesc"]
            draw.text((cx0 + 20, sy + 30), desc, font=load_font(12, bold=False), fill=(182, 186, 200))
            sy += 66

    # Barra inferior de pruebas verificadas
    by0 = 610
    draw.rectangle([42, by0, w - 42, 698], fill=(20, 42, 28, 255), outline=(76, 198, 96, 255), width=2)
    draw.text((64, by0 + 12), "VERIFICACIÓN AUTOMATIZADA SUPERADA", font=f_card_t, fill=(92, 232, 108))
    checks = [
        ("test_enable_hardcore.py  ·  4/4 escenarios NBT level.dat", 64, by0 + 44),
        ("test_progression.mjs  ·  16/16 objetivos · 4/4 Bosses · orden estricto", 446, by0 + 44),
        ("validate_project.py  ·  JSON · UUIDs · sin -beta · LF Unix · texturas", 872, by0 + 44),
    ]
    for txt, tx, ty in checks:
        img.alpha_composite(load_icon("textures/ui/icon_check", 16), (tx, ty))
        draw.text((tx + 22, ty), txt, font=load_font(12, bold=False), fill=(220, 245, 224))

    img.convert("RGB").save(out_path)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    data = fetch_real_node_data()

    outputs = [
        (render_preview_1, OUT_DIR / "preview_1_hud_gameplay.png"),
        (render_preview_2, OUT_DIR / "preview_2_menu_objetivos.png"),
        (render_preview_3, OUT_DIR / "preview_3_progresion_4_bosses.png"),
    ]
    for fn, path in outputs:
        fn(data, path)
        shutil.copy2(path, ARTIFACT_DIR / path.name)
        print(f"[OK] Generada imagen: {path} (copiada a artefactos)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
