#!/usr/bin/env python3
"""Genera iconos pixel-art estilo Minecraft y fondos UI para los packs Hardcore."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
BP_DIR = ROOT / "packs" / "hardcore_objectives_bp"
RP_DIR = ROOT / "packs" / "hardcore_objectives_rp"
UI_DIR = RP_DIR / "textures" / "ui"


def render_grid(grid: List[str], palette: Dict[str, tuple], size: int = 32) -> Image.Image:
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in palette:
                px[x, y] = palette[ch]
    if (w, h) != (size, size):
        img = img.resize((size, size), Image.NEAREST)
    return img


def make_hud_bg(path: Path) -> None:
    img = Image.new("RGBA", (32, 32), (16, 12, 22, 220))
    draw = ImageDraw.Draw(img)
    # Borde exterior oscuro
    draw.rectangle([0, 0, 31, 31], outline=(5, 3, 8, 255))
    # Borde carmesí hardcore interno
    draw.rectangle([1, 1, 30, 30], outline=(168, 32, 48, 255))
    # Línea superior dorada sutil
    draw.line([2, 1, 29, 1], fill=(235, 178, 60, 255))
    # Remaches en esquinas
    for cx, cy in [(2, 2), (29, 2), (2, 29), (29, 29)]:
        img.putpixel((cx, cy), (245, 198, 78, 255))
    # Borde interior sutil
    draw.rectangle([2, 2, 29, 29], outline=(48, 28, 42, 220))
    # Esquinas redondeadas transparentes
    for cx, cy in [(0, 0), (31, 0), (0, 31), (31, 31)]:
        img.putpixel((cx, cy), (0, 0, 0, 0))
    img.save(path)


def make_pack_icon(path: Path, accent: tuple, is_rp: bool = False) -> None:
    # Base 16x16 escalada a 128x128 con corazón hardcore + detalle espada/escudo
    grid = [
        "BBBBBBBBBBBBBBBB",
        "BGGGGGGGGGGGGGGb",
        "BG..RRR..RRR..Gb",
        "BG.RRRRRRRRRR.Gb",
        "BG.RRWWWRRWRR.Gb",
        "BG.RRRRRRRRRR.Gb",
        "BG.RRKKRRKKRR.Gb",
        "BG..RRKKKKRR..Gb",
        "BG...RRRRRR...Gb",
        "BG....RRRR....Gb",
        "BG.....RR.....Gb",
        "BG..AAAAAAAA..Gb",
        "BG.A..YYYY..A.Gb",
        "BG..AAAAAAAA..Gb",
        "Bbbbbbbbbbbbbbbb",
        "BBBBBBBBBBBBBBBB",
    ]
    palette = {
        "B": (18, 12, 22, 255),
        "b": (42, 20, 34, 255),
        "G": accent,
        "R": (210, 32, 48, 255),
        "W": (255, 160, 170, 255),
        "K": (30, 8, 12, 255),
        "A": (190, 200, 220, 255) if not is_rp else (90, 200, 235, 255),
        "Y": (245, 200, 66, 255),
        ".": (28, 20, 34, 255),
    }
    img = render_grid(grid, palette, 128)
    img.save(path)


def draw_glyph_tile(sheet: Image.Image, col: int, row: int, grid: List[str], palette: Dict[str, tuple]) -> None:
    ox, oy = col * 16, row * 16
    px = sheet.load()
    for y, line in enumerate(grid):
        for x, ch in enumerate(line):
            if ch in palette:
                px[ox + x, oy + y] = palette[ch]


def make_glyph_sheet(path: Path) -> None:
    """Genera font/glyph_E0.png (256x256 RGBA, rejilla 16x16 de tiles 16x16px).

    Siluetas y paletas clásicas icónicas de Minecraft (U+E000..U+E00B):
      \\uE000 Carbón      \\uE001 Lingote Cobre  \\uE002 Lingote Hierro \\uE003 Lingote Oro
      \\uE004 Lapislázuli \\uE005 Polvo Redstone \\uE006 Diamante       \\uE007 Esmeralda
      \\uE008 Cuarzo      \\uE009 Debris         \\uE00A Calavera       \\uE00B Reloj
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGBA", (256, 256), (0, 0, 0, 0))

    # \uE000 Carbón (trozo irregular facetado clásico con borde gris legible)
    draw_glyph_tile(sheet, 0, 0, [
        "................",
        "......OOOO......",
        "....OODGGDOO....",
        "...ODGLLLLGDO...",
        "..ODGLLDDLLDDO..",
        "..ODDDMMMMDDDO..",
        ".ODLLDMMMMDLGDO.",
        ".ODDDDKKKKDDDDO.",
        ".ODDDKKKKKKDDDO.",
        "..ODKKKKKKKKDO..",
        "..ODDDKKKKDDDO..",
        "...OODKDDKDOO...",
        "....OODDDDOO....",
        "......OOOO......",
        "................",
        "................",
    ], {
        "O": (72, 74, 86, 255),
        "G": (108, 112, 128, 255),
        "L": (64, 66, 76, 255),
        "M": (38, 40, 48, 255),
        "D": (26, 26, 32, 255),
        "K": (12, 12, 16, 255),
    })

    # Lingote diagonal 3D clásico de Minecraft (reutilizado para Cobre/Hierro/Oro)
    ingot_grid = [
        "................",
        "................",
        "........OOOOO...",
        "......OOHHHHHO..",
        "....OOHHWWWWWOO.",
        "...OHHWWMMMMWOO.",
        "..OOHWWMMMMMWDO.",
        ".OOHWMMMMMMWDDO.",
        ".OOMMMMMMWWDDDO.",
        ".OOMMMMWWDDDDO..",
        ".OOMMWWDDDDDO...",
        "..OOWDDDDDDOO...",
        "...ODDDDDDOO....",
        "....OOOOOO......",
        "................",
        "................",
    ]

    # \uE001 Lingote de Cobre
    draw_glyph_tile(sheet, 1, 0, ingot_grid, {
        "O": (48, 20, 12, 255),
        "H": (244, 156, 108, 255),
        "W": (255, 198, 158, 255),
        "M": (214, 112, 68, 255),
        "D": (146, 68, 38, 255),
    })

    # \uE002 Lingote de Hierro
    draw_glyph_tile(sheet, 2, 0, ingot_grid, {
        "O": (38, 40, 48, 255),
        "H": (236, 238, 244, 255),
        "W": (255, 255, 255, 255),
        "M": (196, 200, 210, 255),
        "D": (126, 130, 144, 255),
    })

    # \uE003 Lingote de Oro
    draw_glyph_tile(sheet, 3, 0, ingot_grid, {
        "O": (72, 46, 8, 255),
        "H": (255, 246, 142, 255),
        "W": (255, 255, 216, 255),
        "M": (248, 198, 46, 255),
        "D": (196, 128, 18, 255),
    })

    # \uE004 Lapislázuli (gema irregular asimétrica azul cobalto clásica)
    draw_glyph_tile(sheet, 4, 0, [
        "................",
        ".......OOO......",
        ".....OOBBBO.....",
        "....OBBWWBBO....",
        "...OBBWLLBBBO...",
        "..OBBLLBBBBBBO..",
        "..OBBBBBBDDBBO..",
        ".OBBBLBBBDLLBBO.",
        ".OBBBLBBBDDDBBO.",
        "..OBBBBBDDDDBO..",
        "..OBBBBDDDDBBO..",
        "...OOBBDDDDOO...",
        ".....OOBBBOO....",
        ".......OOO......",
        "................",
        "................",
    ], {
        "O": (12, 26, 78, 255),
        "B": (38, 92, 224, 255),
        "L": (92, 152, 255, 255),
        "W": (182, 216, 255, 255),
        "D": (22, 52, 152, 255),
    })

    # \uE005 Polvo de Redstone (montón ancho irregular con chispas)
    draw_glyph_tile(sheet, 5, 0, [
        "................",
        "................",
        "................",
        "......O..O......",
        ".....OROORO.....",
        "....ORRWWRRO....",
        "...ORRLLRRRRO...",
        "..OORRLWRRRRRO..",
        ".OORRRRRDRRRRRO.",
        ".ORRRDDRDRRDDOO.",
        "OORDDDDLRRDDDRO.",
        ".OODDDDDDDDDDO..",
        "..OO.OODDDDOO...",
        ".......OOOO.....",
        "................",
        "................",
    ], {
        "O": (68, 6, 6, 255),
        "R": (228, 30, 24, 255),
        "L": (255, 96, 80, 255),
        "W": (255, 206, 194, 255),
        "D": (146, 12, 10, 255),
    })

    # \uE006 Diamante (gema cian clásica de Minecraft)
    draw_glyph_tile(sheet, 6, 0, [
        "................",
        ".....OOOOOO.....",
        "...OOHWWWWHOO...",
        "..OWWLLLLLLWOO..",
        ".OWWLCCCCCCLLOO.",
        ".OCCLCCCCCLCCOO.",
        ".OCCCCCCCCCCCOO.",
        ".OCCCCDDDDCCCOO.",
        "..OCCDDDDDDCCO..",
        "...OCDDDDDDCO...",
        "....OCDDDDCO....",
        ".....OCDDCO.....",
        "......OCCO......",
        ".......OO.......",
        "................",
        "................",
    ], {
        "O": (12, 56, 62, 255),
        "W": (218, 255, 255, 255),
        "H": (166, 248, 250, 255),
        "L": (108, 246, 238, 255),
        "C": (52, 218, 212, 255),
        "D": (24, 156, 166, 255),
    })

    # \uE007 Esmeralda (hexágono vertical alto verde clásico)
    draw_glyph_tile(sheet, 7, 0, [
        "................",
        "......OOOO......",
        "....OOGGGGOO....",
        "...OGWWLLLLGO...",
        "..OGWLLGGGGGO...",
        "..OGLLGGGGDDGO..",
        "..OGGGDDDDDDGO..",
        "..OGGGDLLDDDGO..",
        "..OGGGDLLDDDGO..",
        "..OGGGDDDDDDGO..",
        "..ODGDDDDDDDGO..",
        "...ODDDDDDDDO...",
        "....OODDDDOO....",
        "......OOOO......",
        "................",
        "................",
    ], {
        "O": (8, 48, 20, 255),
        "W": (206, 255, 214, 255),
        "L": (110, 250, 130, 255),
        "G": (28, 214, 78, 255),
        "D": (12, 138, 48, 255),
    })

    # \uE008 Cuarzo del Nether (cristal angular blanco cálido clásico)
    draw_glyph_tile(sheet, 8, 0, [
        "................",
        ".......OO.......",
        ".....OOWWO......",
        "....OOWWWWO..O..",
        "...OWWWLLWW.OWO.",
        "..OWWWLLLLW.WWO.",
        ".OWWLLLLDDWOWLO.",
        ".OWLLLLDDDWWLDO.",
        "..OWLLDDDDDDDO..",
        "...OLLDDDDDDO...",
        "....OLLDDDDO....",
        ".....OODDOO.....",
        ".......OO.......",
        "................",
        "................",
        "................",
    ], {
        "O": (92, 78, 68, 255),
        "W": (255, 252, 246, 255),
        "L": (236, 224, 212, 255),
        "D": (182, 166, 152, 255),
    })

    # \uE009 Escombros Antiguos / Ancient Debris (espiral clásica)
    draw_glyph_tile(sheet, 9, 0, [
        "................",
        ".OOOOOOOOOOOOOO.",
        "OBBWWWWWWWWWWBBO",
        "OBWDDDDDDDDDDWBO",
        "OBWDLLLLLLLLDWBO",
        "OBWDLDDDDDDLDWBO",
        "OBWDLDWWWWLDLWBO",
        "OBWDLDWDDWLDLWBO",
        "OBWDLDWDDWLDLWBO",
        "OBWDLDWWWWLDLWBO",
        "OBWDLDDDDDDLDWBO",
        "OBWDLLLLLLLLDWBO",
        "OBWDDDDDDDDDDWBO",
        "OBBWWWWWWWWWWBBO",
        ".OOOOOOOOOOOOOO.",
        "................",
    ], {
        "O": (34, 18, 16, 255),
        "B": (96, 62, 54, 255),
        "D": (62, 36, 32, 255),
        "L": (132, 88, 76, 255),
        "W": (190, 146, 120, 255),
    })

    # \uE00A Calavera (clásica blanca con cuencas oscuras y dientes)
    draw_glyph_tile(sheet, 10, 0, [
        "................",
        "....OOOOOOOO....",
        "...OWWWWWWWWO...",
        "..OWWWLLLLWWWO..",
        "..OWWWWWWWWWWO..",
        "..OWKKKKKKKKWO..",
        "..OWKDKWWKDKWO..",
        "..OWKKKKKKKKWO..",
        "..OWWWKKKKWWWO..",
        "...OWWWKKWWWO...",
        "...OWDWDWDWDO...",
        "....ODWDWDDO....",
        "....OOOOOOOO....",
        "................",
        "................",
        "................",
    ], {
        "O": (26, 24, 28, 255),
        "W": (232, 230, 224, 255),
        "L": (255, 255, 252, 255),
        "D": (162, 158, 152, 255),
        "K": (28, 26, 30, 255),
    })

    # \uE00B Reloj dorado clásico de Minecraft (cielo azul + sol amarillo)
    draw_glyph_tile(sheet, 11, 0, [
        "................",
        ".....OOOOOO.....",
        "...OOGGGGGGOO...",
        "..OGGYYYYYYGGO..",
        ".OGGYYBBBBYYGGO.",
        ".OGYBBSSSSBBYGO.",
        ".OGYBBSSSSBBYGO.",
        ".OGYBBBBBBBBYGO.",
        ".OGGDDDDDDDDGGO.",
        ".OGGDDDDDDDDGGO.",
        ".OGGDDDDDDDDGGO.",
        "..OGGDDDDDDGGO..",
        "...OOGGGGGGOO...",
        ".....OOOOOO.....",
        "................",
        "................",
    ], {
        "O": (54, 34, 8, 255),
        "G": (246, 198, 48, 255),
        "Y": (255, 232, 112, 255),
        "B": (82, 146, 238, 255),
        "S": (255, 222, 62, 255),
        "D": (34, 38, 62, 255),
    })

    sheet.save(path)


def main() -> None:
    UI_DIR.mkdir(parents=True, exist_ok=True)
    BP_DIR.mkdir(parents=True, exist_ok=True)

    make_hud_bg(UI_DIR / "hc_hud_bg.png")
    make_pack_icon(BP_DIR / "pack_icon.png", (180, 42, 54, 255), is_rp=False)
    make_pack_icon(RP_DIR / "pack_icon.png", (56, 178, 205, 255), is_rp=True)
    make_glyph_sheet(RP_DIR / "font" / "glyph_E0.png")

    # 1. Guardián Anciano (16x16 -> 32x32)
    elder_grid = [
        "......SSSS......",
        "..S..CCCCCC..S..",
        "..SSCCBBBBCCSS..",
        "...CCCLLLLCCC...",
        ".SSCCWWWWWWCCSS.",
        "..CCWWWRRWWWCC..",
        "..CCWWWRRWWWCC..",
        "..CCWWWWWWWWCC..",
        "...CCCLLLLCCC...",
        "..SSCCCCCCCCSS..",
        ".S.CCCBBBBCCC.S.",
        "...CCBBBBBBCC...",
        "....CCSSSSCC....",
        ".....S....S.....",
        "................",
        "................",
    ]
    elder_pal = {
        "C": (205, 210, 198, 255),
        "L": (228, 232, 222, 255),
        "B": (88, 118, 148, 255),
        "S": (52, 86, 112, 255),
        "W": (245, 240, 230, 255),
        "R": (235, 92, 42, 255),
    }
    render_grid(elder_grid, elder_pal, 32).save(UI_DIR / "icon_elder_guardian.png")

    # 2. Dragón del End (16x16 -> 32x32)
    dragon_grid = [
        ".H..HH....HH..H.",
        ".HH.HHBBBBHH.HH.",
        "..BBBBBBBBBBBB..",
        "..BBDDDDDDDDBB..",
        ".BBBDDDDDDDDBBB.",
        ".BBDDMMBBMMDDDB.",
        ".BBDDPPBBPPDDDB.",
        ".BBBDDDDDDDDBBB.",
        "..BBDDDKKDDDBB..",
        "..BBBDDDDDDBBB..",
        "...BBBBBBBBBB...",
        "...BBRRBBBRRB...",
        "....BDDDDDDB....",
        ".....BBBBBB.....",
        "................",
        "................",
    ]
    dragon_pal = {
        "B": (22, 20, 28, 255),
        "D": (42, 36, 52, 255),
        "H": (122, 118, 132, 255),
        "M": (245, 160, 255, 255),
        "P": (195, 50, 235, 255),
        "K": (10, 8, 14, 255),
        "R": (88, 60, 112, 255),
    }
    render_grid(dragon_grid, dragon_pal, 32).save(UI_DIR / "icon_ender_dragon.png")

    # 3. El Wither (16x16 -> 32x32)
    wither_grid = [
        "................",
        ".DDDD..DD..DDDD.",
        ".DWWD.DDDD.DWWD.",
        ".DKKD.DKKD.DKKD.",
        ".DDDD.DDDD.DDDD.",
        "..GG..DKKD..GG..",
        "......DDDD......",
        "....SSSSSSSS....",
        "..DDDDDDDDDDDD..",
        "...DD.SSSS.DD...",
        "....D.SSSS.D....",
        "......DDDD......",
        "......D..D......",
        ".......DD.......",
        "................",
        "................",
    ]
    wither_pal = {
        "D": (34, 34, 40, 255),
        "S": (68, 68, 78, 255),
        "W": (190, 225, 255, 255),
        "K": (12, 12, 16, 255),
        "G": (102, 108, 128, 255),
    }
    render_grid(wither_grid, wither_pal, 32).save(UI_DIR / "icon_wither.png")

    # 4. El Warden (16x16 -> 32x32)
    warden_grid = [
        ".TT..........TT.",
        ".TTT..BBBB..TTT.",
        "..TTBBBBBBBBTT..",
        "...BBDDDDDDBB...",
        "..BBDDCCCCDDBB..",
        "..BBDDCKKCDDBB..",
        "..BBDDCCCCDDBB..",
        "..BBBDDDDDDBBB..",
        "...BBBBBBBBBB...",
        "..BBBCWWWWCBBB..",
        "..BBCWTTTTWCBB..",
        "..BBCWCCCCWCBB..",
        "...BBBCWWCBBB...",
        "....BBBBBBBB....",
        "................",
        "................",
    ]
    warden_pal = {
        "T": (56, 212, 228, 255),
        "C": (24, 152, 168, 255),
        "B": (14, 52, 68, 255),
        "D": (8, 30, 42, 255),
        "K": (4, 16, 24, 255),
        "W": (205, 248, 255, 255),
    }
    render_grid(warden_grid, warden_pal, 32).save(UI_DIR / "icon_warden.png")

    # 5. Objetivo activo (espada/brújula dorada)
    active_grid = [
        "........GGGG....",
        ".......GYYYYG...",
        "......GYYYYYYG..",
        ".....GYYWWWWYG..",
        "....GYYWWYYYYG..",
        "...GYYYYYYYYG...",
        "..GYYYYYYYYG....",
        "..GYYYYYYGG.....",
        "..GYYYYGG.......",
        ".GGYYGG.........",
        "GOOYGG..........",
        "GOOGG...........",
        "GOG.............",
        "GG..............",
        "................",
        "................",
    ]
    active_pal = {
        "G": (122, 74, 12, 255),
        "Y": (250, 208, 56, 255),
        "W": (255, 246, 195, 255),
        "O": (222, 134, 34, 255),
    }
    render_grid(active_grid, active_pal, 32).save(UI_DIR / "icon_active.png")

    # 6. Check verde (Completado)
    check_grid = [
        "................",
        ".............GG.",
        "............GLLG",
        "...........GLLG.",
        "..........GLLG..",
        ".........GLLG...",
        "..GG....GLLG....",
        ".GLLG..GLLG.....",
        "..GLLGGLLG......",
        "...GLLLLG.......",
        "....GLLG........",
        ".....GG.........",
        "................",
        "................",
        "................",
        "................",
    ]
    check_pal = {
        "G": (24, 118, 42, 255),
        "L": (92, 232, 108, 255),
    }
    render_grid(check_grid, check_pal, 32).save(UI_DIR / "icon_check.png")

    # 7. Candado (Bloqueado)
    lock_grid = [
        "................",
        ".....GGGGGG.....",
        "....GSSSSSSG....",
        "....GS....SG....",
        "....GS....SG....",
        "...GGGGGGGGGG...",
        "..GDDDDDDDDDDG..",
        "..GDDLLLLLLDDG..",
        "..GDDLKKKKLDDG..",
        "..GDDLKKKKLDDG..",
        "..GDDLLKKLLDDG..",
        "..GDDLLKKLLDDG..",
        "..GDDLLLLLLDDG..",
        "..GDDDDDDDDDDG..",
        "...GGGGGGGGGG...",
        "................",
    ]
    lock_pal = {
        "G": (36, 38, 46, 255),
        "S": (146, 152, 168, 255),
        "D": (76, 80, 92, 255),
        "L": (118, 124, 140, 255),
        "K": (26, 28, 34, 255),
    }
    render_grid(lock_grid, lock_pal, 32).save(UI_DIR / "icon_lock.png")

    # 8. Trofeo (Resumen 4 Bosses)
    trophy_grid = [
        "................",
        "..GGGGGGGGGGGG..",
        ".GYYYYYYYYYYYYG.",
        "GYYGYYWWWWYYGYYG",
        "GYYGYYYYYYYYGYYG",
        ".GG.GYYYYYYG.GG.",
        "....GYYYYYYG....",
        ".....GYYYYG.....",
        "......GYYG......",
        "......GYYG......",
        ".....GYYYYG.....",
        "....GOOOOOOG....",
        "...GDDDDDDDDG...",
        "...GGGGGGGGGG...",
        "................",
        "................",
    ]
    trophy_pal = {
        "G": (106, 68, 14, 255),
        "Y": (248, 206, 52, 255),
        "W": (255, 248, 208, 255),
        "O": (206, 134, 26, 255),
        "D": (126, 84, 22, 255),
    }
    render_grid(trophy_grid, trophy_pal, 32).save(UI_DIR / "icon_trophy.png")

    # 9. Icono HUD (Pantalla/Monitor)
    hud_grid = [
        "................",
        ".GGGGGGGGGGGGGG.",
        "GBBBBBBBBBBBBBBG",
        "GBCCCCCCCCCCCCBG",
        "GBCCWWWWWWCCCCBG",
        "GBCCCCCCCCCCCCBG",
        "GBCCLLLLLLCCCCBG",
        "GBCCRRRRCCCCCCBG",
        "GBCCCCCCCCCCCCBG",
        "GBBBBBBBBBBBBBBG",
        ".GGGGGGGGGGGGGG.",
        "......GGGG......",
        "....GGGGGGGG....",
        "................",
        "................",
        "................",
    ]
    hud_pal = {
        "G": (52, 58, 72, 255),
        "B": (24, 28, 38, 255),
        "C": (32, 92, 128, 255),
        "W": (225, 245, 255, 255),
        "L": (92, 232, 108, 255),
        "R": (235, 72, 82, 255),
    }
    render_grid(hud_grid, hud_pal, 32).save(UI_DIR / "icon_hud.png")

    print(f"[OK] Assets generados en {UI_DIR} y pack_icon.png en BP/RP.")


if __name__ == "__main__":
    main()
