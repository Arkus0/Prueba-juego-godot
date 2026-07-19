#!/usr/bin/env python3
"""
Generador de pixel-art propio para "Cristales de Aether".

Todo el arte es original y se genera por código (sin assets de terceros ni de
Final Fantasy). Produce hojas de sprites de personajes con ciclo de caminado en
4 direcciones, sprites de enemigos, un atlas de tiles y previews compuestas.

Uso:
    python3 tools/gen_assets.py
"""
from __future__ import annotations
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "assets", "art")

# Frame de personaje: 16 de ancho x 24 de alto.
CW, CH = 16, 24
DIRS = ["down", "up", "left", "right"]  # orden de filas en la hoja
FRAMES = 3  # 0=paso A, 1=idle, 2=paso B

TILE = 16  # tamaño de tile

TRANSPARENT = (0, 0, 0, 0)


def new_img(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), TRANSPARENT)


def px(d: ImageDraw.ImageDraw, x: int, y: int, c) -> None:
    d.point((x, y), fill=c)


def rect(d: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, c) -> None:
    d.rectangle([x0, y0, x1, y1], fill=c)


# ---------------------------------------------------------------------------
# Personajes
# ---------------------------------------------------------------------------
def draw_character_frame(direction: str, phase: int, pal: dict) -> Image.Image:
    """Dibuja un frame chibi humanoide. pal: skin, skin_sh, hair, cloth,
    cloth_sh, boot, eye."""
    img = new_img(CW, CH)
    d = ImageDraw.Draw(img)
    cx = CW // 2  # eje central

    skin, skin_sh = pal["skin"], pal["skin_sh"]
    hair = pal["hair"]
    cloth, cloth_sh = pal["cloth"], pal["cloth_sh"]
    boot = pal["boot"]
    eye = pal.get("eye", (30, 30, 40, 255))
    outline = (25, 20, 30, 255)

    # --- Cabeza (y 2..9) ---
    rect(d, cx - 4, 2, cx + 3, 9, skin)
    # contorno cabeza
    d.rectangle([cx - 4, 2, cx + 3, 9], outline=outline)
    # sombreado mejilla
    rect(d, cx + 2, 6, cx + 3, 8, skin_sh)

    # Pelo segun direccion
    if direction == "up":
        rect(d, cx - 4, 2, cx + 3, 6, hair)         # nuca cubierta
        d.rectangle([cx - 4, 2, cx + 3, 6], outline=outline)
    else:
        rect(d, cx - 4, 2, cx + 3, 4, hair)          # flequillo
        rect(d, cx - 4, 4, cx - 3, 6, hair)          # patillas
        rect(d, cx + 2, 4, cx + 3, 6, hair)
        d.rectangle([cx - 4, 2, cx + 3, 4], outline=outline)

    # Ojos
    if direction == "down":
        px(d, cx - 2, 6, eye)
        px(d, cx + 1, 6, eye)
    elif direction == "left":
        px(d, cx - 2, 6, eye)
    elif direction == "right":
        px(d, cx + 1, 6, eye)
    # up: sin ojos (de espaldas)

    # --- Cuerpo / tunica (y 10..18) ---
    rect(d, cx - 4, 10, cx + 3, 18, cloth)
    d.rectangle([cx - 4, 10, cx + 3, 18], outline=outline)
    rect(d, cx + 2, 12, cx + 3, 17, cloth_sh)        # sombra lateral
    # cinturon
    rect(d, cx - 4, 16, cx + 3, 16, pal.get("belt", (70, 55, 40, 255)))

    # Brazos (oscilan con la fase para dar sensacion de caminar)
    arm_y = 11 + (1 if phase == 0 else (-1 if phase == 2 else 0))
    rect(d, cx - 5, arm_y, cx - 5, arm_y + 4, cloth_sh)   # brazo izq
    rect(d, cx + 4, 11 - (arm_y - 11), cx + 4, 15 - (arm_y - 11), cloth_sh)  # der opuesto
    # manos
    px(d, cx - 5, arm_y + 5, skin)
    px(d, cx + 4, 16 - (arm_y - 11), skin)

    # --- Piernas (y 19..23) con animacion de paso ---
    if phase == 1:
        legL = legR = 0
    elif phase == 0:
        legL, legR = 1, -1
    else:
        legL, legR = -1, 1
    # pierna izquierda
    rect(d, cx - 3, 19, cx - 2, 22 + legL, pal.get("pants", cloth_sh))
    rect(d, cx - 3, 22 + legL, cx - 2, 23 + legL, boot)
    # pierna derecha
    rect(d, cx + 1, 19, cx + 2, 22 + legR, pal.get("pants", cloth_sh))
    rect(d, cx + 1, 22 + legR, cx + 2, 23 + legR, boot)

    return img


def build_character_sheet(name: str, pal: dict) -> None:
    sheet = new_img(CW * FRAMES, CH * len(DIRS))
    for row, direction in enumerate(DIRS):
        for col in range(FRAMES):
            frame = draw_character_frame(direction, col, pal)
            sheet.paste(frame, (col * CW, row * CH), frame)
    sheet.save(os.path.join(ART, "characters", f"{name}.png"))


CHAR_PALETTES = {
    "warrior": dict(  # Kael, guerrero
        skin=(232, 190, 150, 255), skin_sh=(200, 155, 120, 255),
        hair=(90, 55, 35, 255), cloth=(170, 55, 50, 255), cloth_sh=(120, 35, 35, 255),
        boot=(70, 50, 40, 255), belt=(210, 180, 60, 255), pants=(90, 80, 95, 255)),
    "mage": dict(     # Lyra, maga
        skin=(240, 205, 170, 255), skin_sh=(205, 165, 135, 255),
        hair=(210, 180, 60, 255), cloth=(80, 90, 190, 255), cloth_sh=(55, 60, 140, 255),
        boot=(60, 55, 90, 255), belt=(200, 200, 220, 255), pants=(70, 75, 150, 255)),
    "monk": dict(     # Boro, monje
        skin=(210, 160, 120, 255), skin_sh=(175, 130, 95, 255),
        hair=(35, 30, 30, 255), cloth=(90, 160, 90, 255), cloth_sh=(60, 120, 65, 255),
        boot=(80, 60, 45, 255), belt=(120, 90, 60, 255), pants=(70, 110, 70, 255)),
    "villager": dict(
        skin=(228, 185, 148, 255), skin_sh=(195, 150, 118, 255),
        hair=(120, 95, 60, 255), cloth=(150, 130, 105, 255), cloth_sh=(115, 98, 78, 255),
        boot=(80, 65, 50, 255), belt=(90, 75, 55, 255), pants=(100, 90, 78, 255)),
    "king": dict(
        skin=(230, 190, 155, 255), skin_sh=(198, 158, 128, 255),
        hair=(220, 220, 225, 255), cloth=(150, 60, 160, 255), cloth_sh=(110, 40, 120, 255),
        boot=(200, 175, 70, 255), belt=(230, 205, 90, 255), pants=(120, 50, 130, 255)),
}


# ---------------------------------------------------------------------------
# Enemigos (32x32)
# ---------------------------------------------------------------------------
EW, EH = 32, 32


def draw_slime() -> Image.Image:
    img = new_img(EW, EH)
    d = ImageDraw.Draw(img)
    body = (90, 200, 130, 255)
    bsh = (55, 150, 95, 255)
    hi = (170, 240, 190, 255)
    # cuerpo tipo gota
    d.ellipse([4, 10, 27, 30], fill=body, outline=(30, 90, 60, 255))
    d.pieslice([4, 4, 27, 30], 180, 360, fill=body, outline=(30, 90, 60, 255))
    rect(d, 10, 8, 21, 14, body)
    # sombra inferior
    d.ellipse([8, 22, 24, 30], fill=bsh)
    # brillo
    d.ellipse([9, 9, 15, 15], fill=hi)
    # ojos
    rect(d, 12, 17, 13, 19, (20, 30, 30, 255))
    rect(d, 19, 17, 20, 19, (20, 30, 30, 255))
    # boca
    rect(d, 14, 22, 18, 22, (20, 30, 30, 255))
    return img


def draw_bat() -> Image.Image:
    img = new_img(EW, EH)
    d = ImageDraw.Draw(img)
    body = (120, 90, 150, 255)
    wing = (80, 60, 110, 255)
    # alas
    d.polygon([(2, 10), (12, 8), (14, 16), (4, 20)], fill=wing, outline=(40, 30, 60, 255))
    d.polygon([(30, 10), (20, 8), (18, 16), (28, 20)], fill=wing, outline=(40, 30, 60, 255))
    # cuerpo
    d.ellipse([12, 8, 20, 22], fill=body, outline=(40, 30, 60, 255))
    # orejas
    d.polygon([(13, 8), (12, 3), (15, 7)], fill=body)
    d.polygon([(19, 8), (20, 3), (17, 7)], fill=body)
    # ojos
    px(d, 14, 13, (240, 220, 80, 255))
    px(d, 18, 13, (240, 220, 80, 255))
    # colmillos
    px(d, 15, 18, (240, 240, 240, 255))
    px(d, 17, 18, (240, 240, 240, 255))
    return img


def draw_skeleton() -> Image.Image:
    img = new_img(EW, EH)
    d = ImageDraw.Draw(img)
    bone = (225, 225, 210, 255)
    bsh = (170, 170, 155, 255)
    dark = (40, 40, 45, 255)
    # craneo
    rect(d, 11, 4, 20, 12, bone)
    d.rectangle([11, 4, 20, 12], outline=dark)
    rect(d, 13, 8, 14, 10, dark)  # ojo
    rect(d, 17, 8, 18, 10, dark)  # ojo
    rect(d, 14, 12, 17, 12, dark)  # dientes
    # columna / costillas
    rect(d, 15, 13, 16, 24, bone)
    for ry in (15, 18, 21):
        rect(d, 11, ry, 20, ry, bsh)
    # brazos
    rect(d, 8, 14, 10, 15, bone)
    rect(d, 21, 14, 23, 15, bone)
    # espada oxidada
    rect(d, 23, 6, 24, 16, (150, 150, 160, 255))
    rect(d, 22, 16, 25, 17, (110, 90, 60, 255))
    # piernas
    rect(d, 12, 25, 13, 30, bone)
    rect(d, 18, 25, 19, 30, bone)
    return img


def draw_boss() -> Image.Image:
    """Guardián de cristal — enemigo grande."""
    img = new_img(EW, EH)
    d = ImageDraw.Draw(img)
    armor = (110, 120, 160, 255)
    arsh = (70, 80, 120, 255)
    crystal = (130, 210, 235, 255)
    csh = (80, 160, 195, 255)
    dark = (30, 35, 55, 255)
    # cuerpo
    d.polygon([(8, 12), (24, 12), (28, 28), (4, 28)], fill=armor, outline=dark)
    rect(d, 10, 20, 22, 27, arsh)
    # cabeza cristal
    d.polygon([(16, 1), (23, 9), (16, 17), (9, 9)], fill=crystal, outline=dark)
    d.polygon([(16, 1), (16, 17), (9, 9)], fill=csh)
    # ojo
    rect(d, 14, 8, 18, 10, (255, 240, 150, 255))
    px(d, 15, 9, dark); px(d, 17, 9, dark)
    # hombreras cristal
    d.polygon([(4, 11), (10, 10), (9, 16), (3, 16)], fill=crystal, outline=dark)
    d.polygon([(28, 11), (22, 10), (23, 16), (29, 16)], fill=crystal, outline=dark)
    # brazos
    rect(d, 3, 16, 6, 26, armor)
    rect(d, 26, 16, 29, 26, armor)
    return img


ENEMIES = {
    "slime": draw_slime,
    "bat": draw_bat,
    "skeleton": draw_skeleton,
    "crystal_guardian": draw_boss,
}


def build_enemies() -> None:
    for name, fn in ENEMIES.items():
        fn().save(os.path.join(ART, "enemies", f"{name}.png"))


# ---------------------------------------------------------------------------
# Tileset (atlas de 16x16). Orden de columnas -> coords de atlas usadas en .tres
# 0 grass 1 path 2 water 3 tree 4 house_wall 5 house_roof
# 6 dungeon_floor 7 dungeon_wall 8 chest 9 flowers
# ---------------------------------------------------------------------------
def _dither(d, x0, y0, c1, c2):
    for yy in range(TILE):
        for xx in range(TILE):
            px(d, x0 + xx, y0 + yy, c1 if (xx + yy) % 2 == 0 else c2)


def draw_tileset() -> Image.Image:
    n = 10
    img = new_img(TILE * n, TILE)
    d = ImageDraw.Draw(img)

    def at(i):
        return i * TILE

    # 0 grass
    _dither(d, at(0), 0, (86, 160, 78, 255), (74, 146, 68, 255))
    for (gx, gy) in [(3, 4), (9, 7), (6, 11), (12, 2)]:
        px(d, at(0) + gx, gy, (60, 120, 55, 255))
    # 1 path (tierra)
    _dither(d, at(1), 0, (196, 168, 120, 255), (182, 152, 106, 255))
    for (gx, gy) in [(4, 3), (10, 9), (7, 13)]:
        px(d, at(1) + gx, gy, (150, 122, 80, 255))
    # 2 water
    _dither(d, at(2), 0, (66, 120, 210, 255), (54, 104, 190, 255))
    rect(d, at(2) + 2, 5, at(2) + 6, 5, (150, 195, 240, 255))
    rect(d, at(2) + 9, 10, at(2) + 13, 10, (150, 195, 240, 255))
    # 3 tree (sobre grass)
    _dither(d, at(3), 0, (86, 160, 78, 255), (74, 146, 68, 255))
    rect(d, at(3) + 7, 11, at(3) + 8, 15, (110, 80, 50, 255))  # tronco
    d.ellipse([at(3) + 2, 1, at(3) + 13, 12], fill=(48, 128, 66, 255), outline=(30, 90, 45, 255))
    d.ellipse([at(3) + 4, 3, at(3) + 9, 8], fill=(70, 160, 85, 255))
    # 4 house wall
    _dither(d, at(4), 0, (198, 170, 140, 255), (184, 156, 128, 255))
    for yy in range(0, TILE, 4):
        rect(d, at(4), yy, at(4) + TILE - 1, yy, (150, 125, 100, 255))
    # ventana
    rect(d, at(4) + 5, 6, at(4) + 10, 11, (120, 180, 210, 255))
    d.rectangle([at(4) + 5, 6, at(4) + 10, 11], outline=(90, 70, 55, 255))
    # 5 house roof
    _dither(d, at(5), 0, (170, 70, 60, 255), (150, 55, 48, 255))
    rect(d, at(5), 0, at(5) + TILE - 1, 1, (110, 40, 35, 255))
    for yy in range(3, TILE, 4):
        rect(d, at(5), yy, at(5) + TILE - 1, yy, (140, 52, 46, 255))
    # 6 dungeon floor
    _dither(d, at(6), 0, (96, 92, 108, 255), (84, 80, 96, 255))
    d.rectangle([at(6), 0, at(6) + TILE - 1, TILE - 1], outline=(60, 58, 72, 255))
    # 7 dungeon wall
    _dither(d, at(7), 0, (66, 62, 80, 255), (54, 50, 66, 255))
    for yy in range(0, TILE, 5):
        rect(d, at(7), yy, at(7) + TILE - 1, yy, (44, 40, 54, 255))
    for xx in range(0, TILE, 8):
        rect(d, at(7) + xx, 0, at(7) + xx, TILE - 1, (44, 40, 54, 255))
    # 8 chest (sobre dungeon floor)
    _dither(d, at(8), 0, (96, 92, 108, 255), (84, 80, 96, 255))
    rect(d, at(8) + 3, 6, at(8) + 12, 13, (150, 110, 55, 255))
    d.rectangle([at(8) + 3, 6, at(8) + 12, 13], outline=(80, 55, 25, 255))
    rect(d, at(8) + 3, 4, at(8) + 12, 6, (170, 130, 70, 255))
    rect(d, at(8) + 7, 8, at(8) + 8, 11, (230, 210, 90, 255))  # cerradura
    # 9 flowers (sobre grass)
    _dither(d, at(9), 0, (86, 160, 78, 255), (74, 146, 68, 255))
    for (fx, fy, fc) in [(4, 5, (230, 90, 110, 255)), (10, 9, (240, 220, 90, 255)),
                          (7, 12, (200, 120, 230, 255)), (12, 4, (240, 220, 90, 255))]:
        px(d, at(9) + fx, fy, fc)
        px(d, at(9) + fx + 1, fy, fc)
        px(d, at(9) + fx, fy + 1, fc)
    return img


# ---------------------------------------------------------------------------
# Previews compuestas (para ver sin abrir Godot)
# ---------------------------------------------------------------------------
def scale(img: Image.Image, f: int) -> Image.Image:
    return img.resize((img.width * f, img.height * f), Image.NEAREST)


def build_preview_characters(sheets: dict) -> None:
    f = 4
    pad = 10
    names = list(sheets.keys())
    cellw = CW * FRAMES * f
    cellh = CH * len(DIRS) * f
    W = pad + len(names) * (cellw + pad)
    H = pad + cellh + 24
    canvas = Image.new("RGBA", (W, H), (28, 24, 40, 255))
    d = ImageDraw.Draw(canvas)
    x = pad
    for name in names:
        s = scale(sheets[name], f)
        canvas.paste(s, (x, pad + 16), s)
        d.text((x, pad), name, fill=(235, 235, 245, 255))
        x += cellw + pad
    canvas.save(os.path.join(ROOT, "assets", "preview_characters.png"))


def build_preview_enemies() -> None:
    f = 4
    pad = 12
    names = list(ENEMIES.keys())
    cell = EW * f
    W = pad + len(names) * (cell + pad)
    H = pad + cell + 24
    canvas = Image.new("RGBA", (W, H), (28, 24, 40, 255))
    d = ImageDraw.Draw(canvas)
    x = pad
    for name in names:
        s = scale(ENEMIES[name](), f)
        canvas.paste(s, (x, pad + 16), s)
        d.text((x, pad), name, fill=(235, 235, 245, 255))
        x += cell + pad
    canvas.save(os.path.join(ROOT, "assets", "preview_enemies.png"))


def build_preview_map(tileset: Image.Image, sheets: dict) -> None:
    """Compone un pequeño pueblo para mostrar el aspecto del TileMap."""
    def tile(i):
        return tileset.crop((i * TILE, 0, i * TILE + TILE, TILE))

    # indices
    GRASS, PATH, WATER, TREE, WALL, ROOF, DFLOOR, DWALL, CHEST, FLOW = range(10)
    # mapa 20x14
    M = [
        [WATER, WATER, GRASS, GRASS, GRASS, TREE, GRASS, GRASS, GRASS, GRASS, GRASS, TREE, GRASS, GRASS, GRASS, GRASS, TREE, GRASS, GRASS, WATER],
        [WATER, GRASS, GRASS, FLOW, GRASS, GRASS, GRASS, ROOF, ROOF, ROOF, GRASS, GRASS, GRASS, FLOW, GRASS, GRASS, GRASS, GRASS, GRASS, GRASS],
        [GRASS, GRASS, TREE, GRASS, GRASS, GRASS, GRASS, WALL, WALL, WALL, GRASS, GRASS, TREE, GRASS, GRASS, ROOF, ROOF, ROOF, GRASS, GRASS],
        [GRASS, GRASS, GRASS, GRASS, PATH, PATH, PATH, PATH, PATH, PATH, PATH, PATH, PATH, GRASS, GRASS, WALL, WALL, WALL, GRASS, GRASS],
        [GRASS, FLOW, GRASS, GRASS, PATH, GRASS, GRASS, GRASS, GRASS, GRASS, GRASS, GRASS, PATH, GRASS, GRASS, GRASS, PATH, GRASS, GRASS, TREE],
        [GRASS, GRASS, GRASS, GRASS, PATH, GRASS, TREE, GRASS, FLOW, GRASS, TREE, GRASS, PATH, PATH, PATH, PATH, PATH, GRASS, GRASS, GRASS],
        [TREE, GRASS, GRASS, GRASS, PATH, GRASS, GRASS, GRASS, GRASS, GRASS, GRASS, GRASS, PATH, GRASS, GRASS, GRASS, GRASS, GRASS, GRASS, GRASS],
        [GRASS, GRASS, ROOF, ROOF, ROOF, GRASS, GRASS, FLOW, GRASS, GRASS, GRASS, GRASS, PATH, GRASS, TREE, GRASS, GRASS, FLOW, GRASS, GRASS],
        [GRASS, GRASS, WALL, WALL, WALL, GRASS, GRASS, GRASS, GRASS, GRASS, GRASS, GRASS, PATH, GRASS, GRASS, GRASS, GRASS, GRASS, GRASS, WATER],
        [GRASS, GRASS, GRASS, GRASS, GRASS, GRASS, TREE, GRASS, GRASS, GRASS, GRASS, GRASS, PATH, PATH, PATH, PATH, PATH, PATH, WATER, WATER],
    ]
    rows = len(M)
    cols = len(M[0])
    base = Image.new("RGBA", (cols * TILE, rows * TILE), (0, 0, 0, 255))
    for r in range(rows):
        for c in range(cols):
            base.paste(tile(M[r][c]), (c * TILE, r * TILE))
    # coloca personajes sobre el mapa
    def paste_char(sheet, dir_idx, col_x, row_y):
        frame = sheet.crop((1 * CW, dir_idx * CH, 1 * CW + CW, dir_idx * CH + CH))
        base.paste(frame, (col_x * TILE, row_y * TILE - (CH - TILE)), frame)

    paste_char(sheets["warrior"], 0, 12, 6)   # en el camino
    paste_char(sheets["mage"], 0, 11, 6)
    paste_char(sheets["monk"], 0, 13, 6)
    paste_char(sheets["villager"], 3, 8, 4)
    paste_char(sheets["king"], 0, 3, 3)

    out = scale(base, 3)
    out.convert("RGB").save(os.path.join(ROOT, "assets", "preview_map.png"))


def main() -> None:
    sheets = {}
    for name, pal in CHAR_PALETTES.items():
        build_character_sheet(name, pal)
        sheets[name] = Image.open(os.path.join(ART, "characters", f"{name}.png")).convert("RGBA")
    build_enemies()
    tileset = draw_tileset()
    tileset.save(os.path.join(ART, "tiles", "tileset.png"))

    build_preview_characters(sheets)
    build_preview_enemies()
    build_preview_map(tileset, sheets)
    print("Assets generados en assets/art/ y previews en assets/preview_*.png")


if __name__ == "__main__":
    main()
