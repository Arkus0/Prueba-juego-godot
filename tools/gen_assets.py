#!/usr/bin/env python3
"""
Generador de pixel-art propio para "Cristales de Aether" — estilo SNES 16-bit.

Todo el arte es original y se genera por código (sin assets de terceros ni de
Final Fantasy). A diferencia de la primera versión (formas planas), este
generador usa mapas de píxeles dibujados a mano (ASCII art) con contornos,
rampas de 3-4 tonos por material y texturas orgánicas con ruido determinista,
buscando el acabado de los RPG de SNES (Chrono Trigger / FFVI).

Produce:
  - assets/art/characters/*.png  hojas 3 cols (paso A, idle, paso B) x 4 filas
    (down, up, left, right), frames de 16x24
  - assets/art/enemies/*.png     sprites 32x32
  - assets/art/tiles/tileset.png atlas de 10 tiles de 16x16 (índices estables)
  - assets/art/backgrounds/*.png fondos pintados (batalla 320x180, título 320x180)
  - assets/preview_*.png         previews compuestas para revisar sin abrir Godot

Uso:
    python3 tools/gen_assets.py
"""
from __future__ import annotations
import os
import random
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "assets", "art")

CW, CH = 16, 24           # frame de personaje
DIRS = ["down", "up", "left", "right"]
FRAMES = 3                # 0=paso A, 1=idle, 2=paso B
TILE = 16
EW, EH = 32, 32           # sprite de enemigo

TRANSPARENT = (0, 0, 0, 0)
OUTLINE = (34, 24, 42, 255)      # contorno universal (ciruela oscura, no negro puro)


# ---------------------------------------------------------------------------
# Sistema de mapas de píxeles (ASCII art -> imagen)
# ---------------------------------------------------------------------------
def from_map(rows: list[str], colors: dict[str, tuple], size: tuple[int, int]) -> Image.Image:
    """Convierte filas de caracteres en imagen. '.' = transparente."""
    img = Image.new("RGBA", size, TRANSPARENT)
    p = img.load()
    for y, row in enumerate(rows):
        assert len(row) == size[0], f"fila {y} mide {len(row)} != {size[0]}: {row!r}"
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            c = colors.get(ch)
            assert c is not None, f"color no definido para {ch!r} en fila {y}"
            p[x, y] = c
    assert len(rows) == size[1], f"{len(rows)} filas != alto {size[1]}"
    return img


def mirror_rows(rows: list[str]) -> list[str]:
    return [r[::-1] for r in rows]


def shade(c: tuple, f: float) -> tuple:
    """Oscurece (f<1) o aclara (f>1) preservando alpha."""
    r, g, b = (min(255, max(0, int(v * f))) for v in c[:3])
    return (r, g, b, c[3] if len(c) > 3 else 255)


# ---------------------------------------------------------------------------
# Personajes — cabezas por clase (filas 1..11) + cuerpo compartido (12..23)
# Claves: O contorno, S piel, s piel sombra, E ojo, W brillo ojo,
#         H pelo, h pelo luz, D pelo sombra, T accesorio, t accesorio sombra,
#         C tela, c tela sombra, x tela luz, P pantalón, p pantalón sombra,
#         B bota, b bota sombra, . transparente
# ---------------------------------------------------------------------------

# --- Cuerpo compartido, vista DOWN (también sirve para UP) ---
BODY_DOWN = [
    "....OCCCCCCO....",  # 12 hombros
    "...OcCxxCCCcO...",  # 13
    "...OcCxCCCCcO...",  # 14
    "...OcCCCCCCcO...",  # 15
    "...OsTtTTtTsO...",  # 16 manos + cinturón
    "....OCCCCCCO....",  # 17 bajo de la túnica
    "....OPPPPPPO....",  # 18
    "...OPPO..OPPO...",  # 19 piernas
    "...OPpO..OpPO...",  # 20
    "...OBBO..OBBO...",  # 21
    "...ObBO..OBbO...",  # 22
    "...OOOO..OOOO...",  # 23
]

# Piernas al caminar (sustituyen filas 19..23). Paso A; paso B = espejo.
LEGS_DOWN_A = [
    "...OPPO..OPPO...",  # 19
    "...OBBO..OPpO...",  # 20 pierna izq. levantada
    "...ObBO..OBBO...",  # 21
    "...OOOO..ObBO...",  # 22
    ".........OOOO...",  # 23
]

# --- Cuerpo compartido, vista LATERAL (mirando a la izquierda) ---
BODY_SIDE = [
    "....OCCCCCO.....",  # 12
    "....OxCCCcO.....",  # 13
    "....OxCCCcO.....",  # 14
    "....OsCCCcO.....",  # 15 mano delante
    "....OTtTTcO.....",  # 16 cinturón
    "....OCCCCCO.....",  # 17
    "....OPPPPPO.....",  # 18
    "....OPPOPPO.....",  # 19 pierna delante / detrás
    "....OPpOPpO.....",  # 20
    "....OBBOBBO.....",  # 21
    "....ObBObBO.....",  # 22
    "....OOOOOOO.....",  # 23
]

LEGS_SIDE_A = [  # zancada: delante adelantada, detrás estirada atrás
    "...OPPO.OPPO....",  # 19
    "...OPpO..OpPO...",  # 20
    "...OBBO..OBBO...",  # 21
    "...ObBOO.ObBO...",  # 22
    "...OOOO...OOO...",  # 23
]

LEGS_SIDE_B = [  # paso de cruce: piernas casi juntas, un pie alzado
    "....OPPOPPO.....",  # 19
    "....OPpOPpO.....",  # 20
    "....OBBOBBO.....",  # 21
    "....ObBOOOO.....",  # 22 pie trasero alzado
    "....OOOO........",  # 23
]


# --- Cabezas por clase ---
HEADS = {
    "warrior": {  # Kael: pelo castaño rebelde + cinta dorada
        "down": [
            ".....OOOOOO.....",  # 1
            "....OhhHHhhO....",  # 2
            "...OhHHHHHHhO...",  # 3
            "...OHHHHHHHHO...",  # 4
            "...OTTTTTTTTO...",  # 5 cinta
            "...OSSSSSSSsO...",  # 6
            "...OSEWSSEWsO...",  # 7 ojos
            "...OSSSSSSSsO...",  # 8
            "...OsSSSSSSsO...",  # 9
            "....OsSSSSsO....",  # 10
            ".....OOOOOO.....",  # 11
        ],
        "side": [
            ".....OOOOOO.....",
            "....OhhHHHhO....",
            "...OhHHHHHHHO...",
            "...OHHHHHHHHO...",
            "...OTTTTTHHHO...",
            "...OSSSsHHHHO...",
            "...OSEWsHHHHO...",
            "...OSSSsHHHDO...",
            "...OsSSsHHDDO...",
            "....OsSsHHDO....",
            ".....OOOOOO.....",
        ],
        "up": [
            ".....OOOOOO.....",
            "....OhhHHhhO....",
            "...OhHHHHHHhO...",
            "...OHHHHHHHHO...",
            "...OTTTTTTTTO...",
            "...OHHHHHHHHO...",
            "...OHHHHHHHDO...",
            "...ODHHHHHDDO...",
            "...ODDHHHDDDO...",
            "....ODDDDDDO....",
            ".....OOOOOO.....",
        ],
    },
    "mage": {  # Lyra: sombrero azul en punta + melena rubia
        "down": [
            ".......OO.......",  # 1 punta
            "......OxCO......",  # 2
            ".....OxCCCO.....",  # 3
            "....OxCCCCcO....",  # 4
            "..OOCCCCCCCOO...",  # 5 ala
            ".OcCCCCCCCCCcO..",  # 6
            "..OOhhhhhhhOO...",  # 7 flequillo rubio
            "...OSEWSSEWsO...",  # 8
            "...OhSSSSSShO...",  # 9 mechones
            "....OhsSSshO....",  # 10
            ".....OOOOOO.....",  # 11
        ],
        "side": [
            ".......OO.......",
            "......OxCO......",
            ".....OxCCCO.....",
            "....OxCCCCcO....",
            "..OOCCCCCCCOO...",
            ".OcCCCCCCCCCcO..",
            "..OOhhhhhhhOO...",
            "...OSEWshhhhO...",
            "...OSSSshhhhO...",
            "....OsSshhhO....",
            ".....OOOOOO.....",
        ],
        "up": [
            ".......OO.......",
            "......OCxO......",
            ".....OCCCxO.....",
            "....OcCCCCxO....",
            "..OOCCCCCCCOO...",
            ".OcCCCCCCCCCcO..",
            "..OOhhhhhhhOO...",
            "...OhhhhhhhhO...",
            "...OhhhhhhhhO...",
            "....OhhhhhhO....",
            ".....OOOOOO.....",
        ],
    },
    "monk": {  # Boro: rapado con moño alto y piel curtida
        "down": [
            "......OHHO......",  # 1 moño
            ".....OOHHOO.....",  # 2
            "....OSSSSSSO....",  # 3
            "...OSSSSSSSsO...",  # 4
            "...OSSSSSSSsO...",  # 5
            "...ODSSSSSSDO...",  # 6 cejas pobladas
            "...OSEWSSEWsO...",  # 7
            "...OSSSSSSSsO...",  # 8
            "...OsSSSSSSsO...",  # 9
            "....OsSSSSsO....",  # 10
            ".....OOOOOO.....",  # 11
        ],
        "side": [
            "......OHHO......",
            ".....OOHHOO.....",
            "....OSSSSSSO....",
            "...OSSSSSSSsO...",
            "...OSSSSSSSsO...",
            "...ODSSsSSSsO...",
            "...OSEWsSSSsO...",
            "...OSSSsSSSsO...",
            "...OsSSsSSssO...",
            "....OsSsSssO....",
            ".....OOOOOO.....",
        ],
        "up": [
            "......OHHO......",
            ".....OOHHOO.....",
            "....OSSSSSSO....",
            "...OSSSSSSSsO...",
            "...OSSSSSSSsO...",
            "...OSSSSSSssO...",
            "...OsSSSSSssO...",
            "...OsSSSSsssO...",
            "...OssSSssssO...",
            "....OssssssO....",
            ".....OOOOOO.....",
        ],
    },
    "villager": {  # aldeano: pelo castaño con raya y pañuelo
        "down": [
            ".....OOOOOO.....",
            "....OHhhhhHO....",
            "...OHHhHHHHHO...",
            "...OHHHHHHHHO...",
            "...ODHHHHHHDO...",
            "...OSSSSSSSsO...",
            "...OSEWSSEWsO...",
            "...OSSSSSSSsO...",
            "...OsSSSSSSsO...",
            "....OsSSSSsO....",
            ".....OOOOOO.....",
        ],
        "side": [
            ".....OOOOOO.....",
            "....OHhhhhHO....",
            "...OHHhHHHHHO...",
            "...OHHHHHHHHO...",
            "...ODSSsHHHDO...",
            "...OSSSsHHHHO...",
            "...OSEWsHHHHO...",
            "...OSSSsHHHDO...",
            "...OsSSsHHDDO...",
            "....OsSsHHDO....",
            ".....OOOOOO.....",
        ],
        "up": [
            ".....OOOOOO.....",
            "....OHhhhhHO....",
            "...OHHhhhHHHO...",
            "...OHHHHHHHHO...",
            "...OHHHHHHHHO...",
            "...OHHHHHHHDO...",
            "...OHHHHHHHDO...",
            "...ODHHHHHDDO...",
            "...ODDHHHDDDO...",
            "....ODDDDDDO....",
            ".....OOOOOO.....",
        ],
    },
    "king": {  # Rey Aldric: corona dorada + barba blanca
        "down": [
            "...OTO.OTO.OTO..",  # 1 puntas de la corona
            "...OTTTTTTTTO...",  # 2
            "...OTtTtTtTtO...",  # 3
            "...OHHHHHHHHO...",  # 4 pelo blanco
            "...OSSSSSSSsO...",  # 5
            "...OSEWSSEWsO...",  # 6 ojos
            "...OSSSSSSSsO...",  # 7
            "...OHHSSSSHHO...",  # 8 barba por los lados
            "...OHHHHHHHHO...",  # 9 barba
            "....OhHHHHhO....",  # 10
            ".....OOOOOO.....",  # 11
        ],
        "side": [
            "...OTO.OTO......",
            "...OTTTTTTTTO...",
            "...OTtTtTtTtO...",
            "...OHHHHHHHHO...",
            "...OSSSsHHHHO...",
            "...OSEWsHHHHO...",
            "...OSSSsHHHHO...",
            "...OHHSsHHHDO...",
            "...OHHHHHHDDO...",
            "....OhHHHHDO....",
            ".....OOOOOO.....",
        ],
        "up": [
            "...OTO.OTO.OTO..",
            "...OTTTTTTTTO...",
            "...OTtTtTtTtO...",
            "...OHHHHHHHHO...",
            "...OHHHHHHHHO...",
            "...OHHHHHHHDO...",
            "...OHHHHHHHDO...",
            "...ODHHHHHDDO...",
            "...ODDHHHDDDO...",
            "....ODDDDDDO....",
            ".....OOOOOO.....",
        ],
    },
}


CHAR_PALETTES = {
    "warrior": dict(
        S=(236, 193, 152, 255), s=(198, 152, 116, 255),
        H=(122, 76, 44, 255), h=(158, 106, 62, 255), D=(88, 54, 34, 255),
        C=(178, 58, 50, 255), c=(126, 38, 38, 255), x=(214, 96, 74, 255),
        T=(226, 186, 74, 255), t=(168, 128, 44, 255),
        P=(92, 84, 104, 255), p=(66, 60, 80, 255),
        B=(110, 78, 52, 255), b=(78, 54, 38, 255),
    ),
    "mage": dict(
        S=(244, 208, 170, 255), s=(206, 164, 130, 255),
        H=(222, 186, 92, 255), h=(240, 212, 122, 255), D=(178, 142, 62, 255),
        C=(74, 88, 190, 255), c=(50, 58, 138, 255), x=(120, 138, 228, 255),
        T=(226, 226, 240, 255), t=(168, 168, 196, 255),
        P=(62, 68, 148, 255), p=(44, 48, 108, 255),
        B=(58, 52, 96, 255), b=(40, 36, 70, 255),
    ),
    "monk": dict(
        S=(214, 162, 118, 255), s=(174, 126, 90, 255),
        H=(46, 38, 36, 255), h=(74, 62, 58, 255), D=(120, 88, 62, 255),
        C=(96, 164, 88, 255), c=(62, 118, 62, 255), x=(140, 200, 122, 255),
        T=(196, 148, 74, 255), t=(146, 106, 50, 255),
        P=(74, 116, 72, 255), p=(52, 86, 54, 255),
        B=(120, 86, 56, 255), b=(86, 60, 40, 255),
    ),
    "villager": dict(
        S=(232, 189, 150, 255), s=(194, 150, 116, 255),
        H=(128, 98, 60, 255), h=(160, 128, 84, 255), D=(94, 70, 44, 255),
        C=(158, 136, 106, 255), c=(118, 100, 78, 255), x=(190, 168, 134, 255),
        T=(108, 88, 64, 255), t=(80, 64, 46, 255),
        P=(104, 94, 80, 255), p=(76, 68, 58, 255),
        B=(88, 66, 46, 255), b=(62, 46, 34, 255),
    ),
    "king": dict(
        S=(234, 194, 158, 255), s=(198, 158, 126, 255),
        H=(232, 230, 226, 255), h=(250, 250, 248, 255), D=(184, 180, 178, 255),
        C=(156, 62, 168, 255), c=(112, 40, 122, 255), x=(196, 108, 206, 255),
        T=(238, 200, 88, 255), t=(180, 142, 52, 255),
        P=(122, 50, 132, 255), p=(88, 34, 96, 255),
        B=(208, 176, 84, 255), b=(156, 128, 56, 255),
    ),
}


def _char_colors(pal: dict) -> dict:
    colors = {"O": OUTLINE, "E": (32, 28, 44, 255), "W": (250, 250, 252, 255)}
    colors.update(pal)
    return colors


def _compose_frame(head: list[str], body: list[str], legs: list[str] | None,
                   colors: dict) -> Image.Image:
    """head: filas 1..11, body: filas 12..23; legs (opcional) sustituye 19..23."""
    rows = ["." * CW]  # fila 0
    rows += head
    rows += body[:7]                       # filas 12..18
    rows += legs if legs is not None else body[7:]
    return from_map(rows, colors, (CW, CH))


def build_character_sheet(name: str) -> Image.Image:
    pal = CHAR_PALETTES[name]
    colors = _char_colors(pal)
    heads = HEADS[name]
    sheet = Image.new("RGBA", (CW * FRAMES, CH * len(DIRS)), TRANSPARENT)

    def paste(img: Image.Image, col: int, row: int) -> None:
        sheet.paste(img, (col * CW, row * CH), img)

    # DOWN (fila 0) y UP (fila 1): cuerpo frontal, piernas espejadas en paso B
    for row, dkey in ((0, "down"), (1, "up")):
        head = heads[dkey]
        paste(_compose_frame(head, BODY_DOWN, LEGS_DOWN_A, colors), 0, row)
        paste(_compose_frame(head, BODY_DOWN, None, colors), 1, row)
        paste(_compose_frame(head, BODY_DOWN, mirror_rows(LEGS_DOWN_A), colors), 2, row)

    # LEFT (fila 2): lateral; RIGHT (fila 3): espejo del lateral
    head = heads["side"]
    left_a = _compose_frame(head, BODY_SIDE, LEGS_SIDE_A, colors)
    left_i = _compose_frame(head, BODY_SIDE, None, colors)
    left_b = _compose_frame(head, BODY_SIDE, LEGS_SIDE_B, colors)
    for col, img in enumerate((left_a, left_i, left_b)):
        paste(img, col, 2)
        paste(img.transpose(Image.FLIP_LEFT_RIGHT), col, 3)

    sheet.save(os.path.join(ART, "characters", f"{name}.png"))
    return sheet


# ---------------------------------------------------------------------------
# Enemigos — mapas 32x32 dibujados a mano
# ---------------------------------------------------------------------------
SLIME_MAP = [
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "............OOOOOO..............",
    "..........OOggggggOO............",
    ".........OggglllggggO...........",
    "........OggllwwlggggGO..........",
    ".......OgglwwwwlgggggGO.........",
    "......OgglwwwwllggggggGO........",
    "......OglllwwllgggggggGO........",
    ".....OggllllllggggggggGGO.......",
    ".....OgggllllgggggggggGGO.......",
    "....OgggggggggggggggggGGGO......",
    "....OgggEEgggggEEggggggGGO......",
    "....OgggEEgggggEEggggggGGO......",
    "...OggggggggggggggggggggGGO.....",
    "...OgggggWWggggggggggggGGGO.....",
    "...OggggggggEEEEEggggggGGGO.....",
    "...OGgggggggggggggggggGGGGO.....",
    "...OGGgggggggggggggggGGGGGO.....",
    "...OGGGgggggggggggggGGGGGGO.....",
    "....OGGGGgggggggggGGGGGGGO......",
    "....OGGGGGGGGGGGGGGGGGGGGO......",
    ".....OOGGGGGGGGGGGGGGGGOO.......",
    ".......OOOOOOOOOOOOOOOO.........",
    "................................",
    "..%%%%%%%%%%%%%%%%%%%%%%%%......",
    "................................",
    "................................",
    "................................",
]
SLIME_COLORS = {
    "O": (24, 74, 52, 255), "g": (96, 204, 134, 255), "G": (54, 148, 96, 255),
    "l": (168, 236, 190, 255), "w": (224, 252, 232, 255),
    "E": (26, 40, 38, 255), "W": (255, 255, 255, 255),
    "%": (0, 0, 0, 60),
}

def build_bat() -> Image.Image:
    """Murciélago con alas desplegadas, membranas con nervios y cuerpo peludo."""
    img = Image.new("RGBA", (EW, EH), TRANSPARENT)
    d = ImageDraw.Draw(img)
    dark = (36, 24, 52, 255)
    mem = (98, 68, 132, 255)
    mem_l = (128, 94, 162, 255)
    fur = (88, 62, 118, 255)
    fur_l = (116, 86, 148, 255)

    # ala izquierda: membrana festoneada desde el hombro hasta la punta
    left = [(13, 10), (7, 5), (2, 4), (1, 13), (4, 18), (6, 14), (9, 19), (12, 15)]
    d.polygon(left, fill=mem, outline=dark)
    right = [(EW - 1 - x, y) for (x, y) in left]
    d.polygon(right, fill=mem, outline=dark)
    # nervios de la membrana
    for (x0, y0, x1, y1) in ((12, 11, 3, 6), (12, 13, 4, 16), (11, 14, 8, 18)):
        d.line([(x0, y0), (x1, y1)], fill=dark)
        d.line([(31 - x0, y0), (31 - x1, y1)], fill=dark)
    # borde superior iluminado
    d.line([(13, 9), (3, 4)], fill=mem_l)
    d.line([(18, 9), (28, 4)], fill=mem_l)

    # orejas
    d.polygon([(12, 9), (12, 3), (15, 8)], fill=fur, outline=dark)
    d.polygon([(19, 9), (19, 3), (16, 8)], fill=fur, outline=dark)
    # cuerpo peludo
    d.ellipse([11, 7, 20, 21], fill=fur, outline=dark)
    d.ellipse([13, 9, 17, 14], fill=fur_l)          # luz en la frente
    # flecos del pelaje en la barriga
    for fx in (12, 14, 16, 18):
        d.point((fx, 20), fill=dark)
    # ojos rojos y colmillos
    d.rectangle([13, 12, 14, 13], fill=(242, 88, 88, 255))
    d.rectangle([17, 12, 18, 13], fill=(242, 88, 88, 255))
    d.point((13, 12), fill=(255, 170, 170, 255))
    d.point((17, 12), fill=(255, 170, 170, 255))
    d.point((14, 17), fill=(250, 246, 240, 255))
    d.point((17, 17), fill=(250, 246, 240, 255))
    # patitas
    d.line([(14, 22), (13, 24)], fill=dark)
    d.line([(17, 22), (18, 24)], fill=dark)
    # sombra en el suelo
    d.ellipse([8, 27, 23, 29], fill=(0, 0, 0, 60))
    return img

SKELETON_MAP = [
    "................................",
    "..........OOOOOO................",
    ".........ObbbbbbO...............",
    "........ObwwwwwwbO....OSO.......",
    "........OwwwwwwwwO....OSO.......",
    "........OwwwwwwwwO...OSSSO......",
    "........OwOOwwOOwO...OSsSO......",
    "........OwORwwORwO...OSsSO......",
    "........OwwwwwwwwO...OSsSO......",
    ".........OwwwwwwO....OSsSO......",
    ".........ObObObO.....OSsSO......",
    "..........OwwwO......OSsSO......",
    "......OOO.OwwwO......OSsSO......",
    ".....ObwwOOOwOOOO....OSsSO......",
    "....ObwO.ObwwwbOwwO..OSsSO......",
    "....OwO..OwwwwwO.wwwOOOOOOO.....",
    "...OwO..Owbwwbwo..wwOtttttO.....",
    "...OwO..OwwwwwO.....OOtttOO.....",
    "...OwwO.Owbwwbwo.....OwwwO......",
    "....OwO.OwwwwwO......OwwOO......",
    ".....OOOOwbwwbwo.....OwwO.......",
    "........OwwwwwO......OOO........",
    ".........OwOwO..................",
    ".........OwOwO..................",
    ".........OwOwO..................",
    "........OwwOwwO.................",
    "........OwOOOwO.................",
    "......OOwwO.OwwOO...............",
    "......OOOO...OOOO...............",
    "..%%%%%%%%%%%%%%%%%%............",
    "................................",
    "................................",
]
SKELETON_COLORS = {
    "O": (38, 34, 46, 255), "o": (38, 34, 46, 255),
    "w": (230, 228, 212, 255), "b": (178, 174, 154, 255),
    "R": (222, 64, 64, 255),
    "S": (164, 168, 182, 255), "s": (120, 124, 142, 255),  # hoja de la espada
    "t": (128, 96, 58, 255),                                # empuñadura
    "%": (0, 0, 0, 60),
}

BOSS_MAP = [
    "..............OO................",
    ".............OccO...............",
    "............OccllO..............",
    "...........OcclwwlO.............",
    "..........OccllwwllO............",
    ".........OccclllllllO...........",
    ".........OYYYcllllllO...........",
    ".........OYyYclllllcO...........",
    "..OOO....OcccclllcccO....OOO....",
    ".OcclO....OccclllccO....OllcO...",
    "OcllwlO....OcclllcO....OlwllcO..",
    "OclwwllOOOOOAAAAAAOOOOOllwwlcO..",
    ".OllwlOAAaaAAAAAAAAaaAAOlwllO...",
    ".OcllOAAaAAAAAAAAAAAaAAOllcO....",
    "..OOOAAaAAGGAAAAAAGGAAaAAOOO....",
    "....OAaAAGGGGAAAAGGGGAAaAO......",
    "....OAaAGGwwGGAAGGwwGGAaAO......",
    "....OAAAGGwGGGAAGGGwGGAAAO......",
    "....OAAAAGGGGAAAAGGGGAAAAO......",
    "....OAAaAAGGAAAAAAGGAAaAAO......",
    "...OAAaAAAAAAAAAAAAAAAaAAAO.....",
    "...OAaAAAAAAaaaaAAAAAAAaAAO.....",
    "...OAaAAAAaaAAAAaaAAAAAaAAO.....",
    "...OAAAAaaAAAAAAAAaaAAAAAAO.....",
    "..OAAAaaAAAAAAAAAAAAaaAAAAAO....",
    "..OAAaAAAAAAAAAAAAAAAAaAAAAO....",
    "..OAAAAAAOOOOOOOOOOAAAAAAAAO....",
    "...OOOOOOOllcOOcllOOOOOOOOO.....",
    "......OcllwlO..OlwllcO..........",
    "......OOOOOOO..OOOOOOO..........",
    "..%%%%%%%%%%%%%%%%%%%%%%%%......",
    "................................",
]
BOSS_COLORS = {
    "O": (26, 30, 52, 255),
    "l": (134, 216, 238, 255), "w": (222, 250, 254, 255), "c": (76, 158, 196, 255),
    "A": (112, 122, 168, 255), "a": (78, 86, 128, 255),
    "G": (255, 224, 120, 255),
    "Y": (255, 240, 160, 255), "y": (40, 36, 60, 255),
    "%": (0, 0, 0, 60),
}

ENEMY_MAPS = {
    "slime": (SLIME_MAP, SLIME_COLORS),
    "skeleton": (SKELETON_MAP, SKELETON_COLORS),
    "crystal_guardian": (BOSS_MAP, BOSS_COLORS),
}


def build_enemies() -> dict:
    out = {}
    for name, (rows, colors) in ENEMY_MAPS.items():
        out[name] = from_map(rows, colors, (EW, EH))
    out["bat"] = build_bat()
    for name in ("slime", "bat", "skeleton", "crystal_guardian"):
        out[name].save(os.path.join(ART, "enemies", f"{name}.png"))
    return out


# ---------------------------------------------------------------------------
# Tileset — texturas orgánicas con ruido determinista (nada de tablero)
# 0 grass 1 path 2 water 3 tree 4 house_wall 5 house_roof
# 6 dungeon_floor 7 dungeon_wall 8 chest 9 flowers
# ---------------------------------------------------------------------------
def _tile_img() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (TILE, TILE), TRANSPARENT)
    return img, ImageDraw.Draw(img)


GRASS_BASE = (92, 158, 70, 255)
GRASS_DARK = (74, 134, 58, 255)
GRASS_DARK2 = (58, 112, 48, 255)
GRASS_LIGHT = (122, 184, 88, 255)


def tile_grass(seed: int = 11) -> Image.Image:
    img, d = _tile_img()
    d.rectangle([0, 0, TILE - 1, TILE - 1], fill=GRASS_BASE)
    rng = random.Random(seed)
    p = img.load()
    # manchas suaves de tono
    for _ in range(5):
        x, y = rng.randrange(TILE), rng.randrange(TILE)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (0, 2)):
            if rng.random() < 0.7:
                p[(x + dx) % TILE, (y + dy) % TILE] = GRASS_DARK
    # matas de hierba (V invertida de 2-3 px)
    for _ in range(6):
        x, y = rng.randrange(1, TILE - 1), rng.randrange(1, TILE - 1)
        c = GRASS_DARK2 if rng.random() < 0.6 else GRASS_LIGHT
        p[x, y] = c
        p[x - 1, (y + 1) % TILE] = c
        if rng.random() < 0.5:
            p[x + 1, (y + 1) % TILE] = c
    # destellos de luz
    for _ in range(4):
        p[rng.randrange(TILE), rng.randrange(TILE)] = GRASS_LIGHT
    return img


def tile_path(seed: int = 23) -> Image.Image:
    img, d = _tile_img()
    base = (202, 172, 122, 255)
    dark = (178, 146, 100, 255)
    dark2 = (150, 120, 82, 255)
    light = (222, 196, 148, 255)
    d.rectangle([0, 0, TILE - 1, TILE - 1], fill=base)
    rng = random.Random(seed)
    p = img.load()
    # vetas horizontales irregulares
    for _ in range(5):
        y = rng.randrange(TILE)
        x0 = rng.randrange(TILE)
        ln = rng.randrange(3, 7)
        for i in range(ln):
            p[(x0 + i) % TILE, y] = dark
    # piedrecillas
    for _ in range(4):
        x, y = rng.randrange(TILE - 1), rng.randrange(TILE - 1)
        p[x, y] = dark2
        p[x + 1, y] = light
    # granos claros
    for _ in range(5):
        p[rng.randrange(TILE), rng.randrange(TILE)] = light
    return img


def tile_water(seed: int = 37) -> Image.Image:
    img, d = _tile_img()
    deep = (38, 84, 172, 255)
    base = (54, 108, 198, 255)
    lite = (86, 146, 222, 255)
    foam = (172, 210, 246, 255)
    rng = random.Random(seed)
    p = img.load()
    for y in range(TILE):
        for x in range(TILE):
            p[x, y] = base if y % 8 < 5 else deep
    # crestas de ola claras (guiones desplazados)
    for y, off in ((2, 1), (6, 7), (10, 3), (14, 9)):
        for i in range(4):
            p[(off + i) % TILE, y] = lite
        p[(off + 1) % TILE, y] = foam
    # motas de espuma
    for _ in range(3):
        p[rng.randrange(TILE), rng.randrange(TILE)] = lite
    return img


TREE_MAP = [
    "....OOOOOO......",
    "..OOlllllhOO....",
    ".OlhhlllllllO...",
    ".OhhllllGGllO...",
    "OlhllllGGGGllO..",
    "OllllGGGGGGGlO..",
    "OlGGGGGGGGGGGO..",
    "OGGGGGDGGDGGGO..",
    ".OGGDDGGGGDGO...",
    ".OGDDDGDDDDGO...",
    "..ODDDDDDDDO....",
    "...OODDtDOO.....",
    ".....OttO.......",
    ".....OttO.......",
    "....OttttO......",
    "..~~OOOOOO~~....",
]
def tile_tree() -> Image.Image:
    base = tile_grass(seed=41)
    colors = {
        "O": (28, 66, 36, 255),
        "l": (96, 172, 84, 255), "h": (138, 204, 108, 255),
        "G": (62, 130, 60, 255), "D": (40, 96, 46, 255),
        "t": (104, 72, 44, 255), "~": (44, 92, 44, 160),
    }
    overlay = from_map(TREE_MAP, colors, (TILE, TILE))
    base.paste(overlay, (0, 0), overlay)
    return base


WALL_MAP = [
    "tttttttttttttttt",
    "wWWWWwwwwWWWWwwt",
    "wWWWWwwwwWWWWwwt",
    "ttttttttttttttdt",
    "wwOOOOOOwwwWWwdt",
    "wWOffgfOwWwWWwdt",
    "wWOfgffOwWwwwwdt",
    "wwOffffOwwwWWwdt",
    "wWOfffgOwWwWWwdt",
    "wWOffffOwWwwwwdt",
    "wwOOOOOOwwwWWwdt",
    "ttttttttttttttdt",
    "wWWWwwwWWWWwwwdt",
    "wWWWwwwWWWWwwwdt",
    "wwwwwwwwwwwwwddt",
    "dddddddddddddddt",
]
def tile_house_wall() -> Image.Image:
    colors = {
        "w": (206, 178, 142, 255), "W": (222, 196, 160, 255),
        "d": (168, 138, 104, 255),
        "t": (110, 78, 52, 255),                       # vigas de madera
        "O": (86, 60, 40, 255),                        # marco de ventana
        "f": (110, 170, 205, 255), "g": (160, 208, 232, 255),  # cristal
    }
    return from_map(WALL_MAP, colors, (TILE, TILE))


def tile_roof(seed: int = 53) -> Image.Image:
    img, d = _tile_img()
    base = (172, 70, 58, 255)
    dark = (140, 52, 46, 255)
    dark2 = (108, 38, 36, 255)
    light = (204, 100, 74, 255)
    p = img.load()
    rng = random.Random(seed)
    for y in range(TILE):
        for x in range(TILE):
            p[x, y] = base
    # filas de tejas con juntas alternadas
    for row in range(4):
        y0 = row * 4
        for x in range(TILE):
            p[x, y0 + 3] = dark2                     # sombra bajo cada fila
            p[x, y0] = light if row == 0 else base   # luz en la cumbrera
        off = 0 if row % 2 == 0 else 3
        for x in range(off, TILE, 6):
            p[x, y0 + 1] = dark
            p[x, y0 + 2] = dark
    # desgaste sutil
    for _ in range(4):
        p[rng.randrange(TILE), rng.randrange(TILE)] = dark
    return img


def tile_dungeon_floor(seed: int = 67) -> Image.Image:
    img, d = _tile_img()
    base = (104, 100, 118, 255)
    dark = (86, 82, 100, 255)
    mortar = (62, 58, 76, 255)
    light = (128, 124, 142, 255)
    p = img.load()
    rng = random.Random(seed)
    for y in range(TILE):
        for x in range(TILE):
            p[x, y] = base
    # losas 8x8 con juntas
    for y in range(TILE):
        p[7, y] = mortar
        p[15, y] = mortar
    for x in range(TILE):
        p[x, 7] = mortar
        p[x, 15] = mortar
    # cada losa: esquina iluminada y borde sombreado
    for (bx, by) in ((0, 0), (8, 0), (0, 8), (8, 8)):
        p[bx, by] = light
        p[bx + 1, by] = light
        p[bx, by + 1] = light
        for i in range(7):
            p[bx + 6, by + i] = dark
            p[bx + i, by + 6] = dark
    # grietas
    for _ in range(3):
        x, y = rng.randrange(1, 6), rng.randrange(1, 6)
        bx, by = rng.choice(((0, 0), (8, 0), (0, 8), (8, 8)))
        p[bx + x, by + y] = mortar
        p[bx + x + 1, by + y + 1] = dark
    return img


def tile_dungeon_wall(seed: int = 79) -> Image.Image:
    img, d = _tile_img()
    base = (74, 68, 92, 255)
    dark = (56, 50, 72, 255)
    mortar = (38, 34, 52, 255)
    light = (96, 90, 116, 255)
    moss = (68, 104, 74, 255)
    p = img.load()
    rng = random.Random(seed)
    for y in range(TILE):
        for x in range(TILE):
            p[x, y] = base
    # hiladas de ladrillo (4 px de alto), juntas alternadas
    for row in range(4):
        y0 = row * 4
        for x in range(TILE):
            p[x, y0 + 3] = mortar
        off = 0 if row % 2 == 0 else 4
        for x in range(off, TILE, 8):
            for i in range(3):
                p[x, y0 + i] = mortar
        # luz arriba de cada ladrillo, sombra abajo
        for x in range(TILE):
            if p[x, y0] == base:
                p[x, y0] = light
            if p[x, y0 + 2] == base:
                p[x, y0 + 2] = dark
    # musgo disperso
    for _ in range(4):
        x, y = rng.randrange(TILE), rng.randrange(TILE)
        p[x, y] = moss
    return img


CHEST_MAP = [
    "................",
    "................",
    "................",
    "...OOOOOOOOOO...",
    "..OllwwwwwwllO..",
    "..OlmmmmmmmmlO..",
    "..OTmmmmmmmmTO..",
    "..OOOOOOOOOOOO..",
    "..OTmGGmmGGmTO..",
    "..OmmmGyGmmmmO..",
    "..OmmmGGGmmmmO..",
    "..OdmmmyGmmmdO..",
    "..OddmmmmmmddO..",
    "..OTddddddddTO..",
    "...OOOOOOOOOO...",
    "................",
]
def tile_chest() -> Image.Image:
    base = tile_dungeon_floor(seed=68)
    colors = {
        "O": (52, 34, 22, 255),
        "w": (196, 148, 84, 255), "l": (168, 122, 66, 255),
        "m": (140, 100, 54, 255), "d": (108, 76, 42, 255),
        "T": (216, 186, 96, 255),                     # herrajes dorados
        "G": (238, 210, 100, 255), "y": (170, 140, 52, 255),  # cerradura
    }
    overlay = from_map(CHEST_MAP, colors, (TILE, TILE))
    base.paste(overlay, (0, 0), overlay)
    return base


def tile_flowers() -> Image.Image:
    base = tile_grass(seed=97)
    p = base.load()
    stem = (44, 96, 42, 255)
    def flower(x, y, petal, center=(246, 226, 110, 255)):
        p[x, y - 1] = petal
        p[x - 1, y] = petal
        p[x + 1, y] = petal
        p[x, y + 1] = petal
        p[x, y] = center
        p[x, y + 2] = stem
    flower(4, 4, (238, 104, 128, 255))
    flower(11, 7, (240, 240, 246, 255))
    flower(6, 11, (196, 122, 232, 255))
    p[13, 12] = (246, 226, 110, 255)
    p[13, 13] = stem
    return base


def draw_tileset() -> Image.Image:
    tiles = [
        tile_grass(), tile_path(), tile_water(), tile_tree(),
        tile_house_wall(), tile_roof(), tile_dungeon_floor(),
        tile_dungeon_wall(), tile_chest(), tile_flowers(),
    ]
    img = Image.new("RGBA", (TILE * len(tiles), TILE), TRANSPARENT)
    for i, t in enumerate(tiles):
        img.paste(t, (i * TILE, 0))
    return img


# ---------------------------------------------------------------------------
# Fondos pintados (320x180, se escalan x2 en el juego)
# ---------------------------------------------------------------------------
BGW, BGH = 320, 180


def _dither_band(p, y0: int, y1: int, c1, c2, rng) -> None:
    """Transición con tramado irregular entre dos colores."""
    for y in range(y0, y1):
        t = (y - y0) / max(1, (y1 - y0))
        for x in range(BGW):
            p[x, y] = c2 if rng.random() < t else c1



def build_battle_background() -> Image.Image:
    img = Image.new("RGBA", (BGW, BGH), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    rng = random.Random(2026)
    p = img.load()

    # El horizonte va alto (y~52): la zona de combate (mitad inferior de la
    # pantalla) debe ser suelo para que los sprites pisen terreno, como en FFVI.
    # cielo de caverna: gradiente índigo profundo
    bands = [(14, 12, 36, 255), (22, 18, 52, 255), (32, 26, 70, 255)]
    for i, c in enumerate(bands):
        d.rectangle([0, i * 12, BGW - 1, (i + 1) * 12 - 1], fill=c)
    d.rectangle([0, 36, BGW - 1, 56], fill=(42, 34, 84, 255))
    for i in range(2):
        _dither_band(p, (i + 1) * 12 - 3, (i + 1) * 12 + 3, bands[i], bands[i + 1], rng)
    _dither_band(p, 33, 39, bands[2], (42, 34, 84, 255), rng)

    # pared rocosa lejana (silueta)
    far = (28, 24, 60, 255)
    pts = [(0, 40)]
    x = 0
    while x < BGW:
        x += rng.randrange(14, 30)
        pts.append((min(x, BGW), rng.randrange(18, 44)))
    pts += [(BGW, 58), (0, 58)]
    d.polygon(pts, fill=far)

    # estalactitas
    st = (10, 8, 26, 255)
    for sx in range(8, BGW, 34):
        w = rng.randrange(5, 10)
        h = rng.randrange(10, 24)
        d.polygon([(sx, 0), (sx + w, 0), (sx + w // 2, h)], fill=st)

    # pared media con textura
    mid = (44, 38, 84, 255)
    mid_dark = (36, 30, 70, 255)
    d.rectangle([0, 44, BGW - 1, 56], fill=mid)
    for _ in range(160):
        x, y = rng.randrange(BGW), rng.randrange(44, 56)
        p[x, y] = mid_dark
    _dither_band(p, 42, 47, far, mid, rng)

    # suelo de piedra con perspectiva (más claro cerca del espectador)
    floor1 = (58, 50, 82, 255)
    floor2 = (68, 58, 92, 255)
    floor3 = (78, 66, 102, 255)
    d.rectangle([0, 56, BGW - 1, 92], fill=floor1)
    d.rectangle([0, 92, BGW - 1, 136], fill=floor2)
    d.rectangle([0, 136, BGW - 1, BGH - 1], fill=floor3)
    _dither_band(p, 88, 96, floor1, floor2, rng)
    _dither_band(p, 132, 140, floor2, floor3, rng)
    for _ in range(900):  # grano del suelo
        x, y = rng.randrange(BGW), rng.randrange(58, BGH)
        c = p[x, y]
        p[x, y] = shade(c, 0.88 if rng.random() < 0.5 else 1.1)
    # losas insinuadas (líneas horizontales tenues cada vez más espaciadas)
    for y in (74, 98, 128, 162):
        for x in range(0, BGW, 2):
            if rng.random() < 0.75:
                p[x, y] = shade(floor2, 0.78)
    # piedras sueltas
    for _ in range(16):
        x, y = rng.randrange(4, BGW - 6), rng.randrange(62, BGH - 4)
        w = rng.randrange(2, 5)
        d.ellipse([x, y, x + w, y + w - 1], fill=shade(floor2, 0.7))
        p[x + 1, y] = shade(floor1, 1.25)

    # cristales luminosos (el sello de la Cueva de Cristal)
    def crystal(cx, base_y, h, w, hue):
        body = hue
        lite = shade(hue, 1.45)
        core = (232, 250, 254, 255)
        dark = shade(hue, 0.6)
        d.polygon([(cx - w, base_y), (cx, base_y - h), (cx + w, base_y)], fill=body)
        d.polygon([(cx - w // 2, base_y), (cx, base_y - h + 2), (cx, base_y)], fill=lite)
        d.line([(cx, base_y - h + 2), (cx, base_y)], fill=core)
        d.line([(cx + w - 1, base_y), (cx + 1, base_y - h + 3)], fill=dark)
        # halo
        for _ in range(6):
            hx = cx + rng.randrange(-w - 4, w + 5)
            hy = base_y - rng.randrange(0, h + 4)
            if 0 <= hx < BGW and 0 <= hy < BGH:
                p[hx, hy] = shade(lite, 1.1)

    cyan = (94, 196, 226, 255)
    violet = (150, 110, 220, 255)
    # cristales grandes en los bordes (no tapan a los combatientes)
    crystal(16, 74, 30, 7, cyan)
    crystal(32, 70, 18, 5, cyan)
    crystal(302, 78, 36, 8, violet)
    crystal(286, 72, 20, 5, violet)
    # cristales pequeños contra la pared del fondo
    crystal(96, 57, 12, 3, cyan)
    crystal(164, 57, 10, 3, violet)
    crystal(228, 57, 13, 3, cyan)

    return img


def build_title_background() -> Image.Image:
    img = Image.new("RGBA", (BGW, BGH), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    rng = random.Random(777)
    p = img.load()

    # cielo nocturno con gradiente
    bands = [(10, 10, 30, 255), (16, 14, 44, 255), (24, 20, 62, 255),
             (36, 28, 84, 255), (52, 40, 108, 255)]
    bh = BGH // len(bands)
    for i, c in enumerate(bands):
        d.rectangle([0, i * bh, BGW - 1, (i + 1) * bh - 1], fill=c)
    for i in range(len(bands) - 1):
        _dither_band(p, (i + 1) * bh - 4, (i + 1) * bh + 4, bands[i], bands[i + 1], rng)

    # estrellas
    for _ in range(90):
        x, y = rng.randrange(BGW), rng.randrange(0, 110)
        p[x, y] = (220, 224, 244, 255) if rng.random() < 0.8 else (255, 255, 255, 255)
    for _ in range(6):  # estrellas con destello en cruz
        x, y = rng.randrange(6, BGW - 6), rng.randrange(6, 90)
        c = (255, 255, 255, 255)
        p[x, y] = c
        p[x - 1, y] = (180, 190, 230, 255)
        p[x + 1, y] = (180, 190, 230, 255)
        p[x, y - 1] = (180, 190, 230, 255)
        p[x, y + 1] = (180, 190, 230, 255)

    # montañas lejanas y cercanas
    def ridge(base_y, jag, color):
        pts = [(0, base_y)]
        x = 0
        while x < BGW:
            x += rng.randrange(18, 42)
            pts.append((min(x, BGW), base_y - rng.randrange(0, jag)))
        pts += [(BGW, BGH), (0, BGH)]
        d.polygon(pts, fill=color)

    ridge(150, 46, (34, 28, 64, 255))
    ridge(166, 30, (24, 20, 48, 255))

    # gran cristal central flotante
    cx, cy = BGW // 2, 92
    body = (110, 200, 232, 255)
    lite = (180, 236, 250, 255)
    core = (240, 252, 255, 255)
    dark = (62, 132, 174, 255)
    d.polygon([(cx - 14, cy), (cx, cy - 40), (cx + 14, cy), (cx, cy + 26)], fill=body)
    d.polygon([(cx - 7, cy), (cx, cy - 36), (cx, cy + 22)], fill=lite)
    d.line([(cx, cy - 36), (cx, cy + 22)], fill=core)
    d.polygon([(cx + 6, cy - 4), (cx + 13, cy), (cx, cy + 24)], fill=dark)
    # destellos alrededor
    for ang in range(10):
        sx = cx + rng.randrange(-34, 35)
        sy = cy + rng.randrange(-46, 40)
        p[sx, sy] = lite
    # halo suave
    for _ in range(50):
        hx = cx + rng.randrange(-40, 41)
        hy = cy + rng.randrange(-50, 44)
        if abs(hx - cx) + abs(hy - cy) < 52 and rng.random() < 0.4:
            c = p[hx, hy]
            p[hx, hy] = shade(c, 1.25)

    return img


# ---------------------------------------------------------------------------
# Previews compuestas (para revisar sin abrir Godot)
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


def build_preview_enemies(enemies: dict) -> None:
    f = 4
    pad = 12
    names = list(enemies.keys())
    cell = EW * f
    W = pad + len(names) * (cell + pad)
    H = pad + cell + 24
    canvas = Image.new("RGBA", (W, H), (28, 24, 40, 255))
    d = ImageDraw.Draw(canvas)
    x = pad
    for name in names:
        s = scale(enemies[name], f)
        canvas.paste(s, (x, pad + 16), s)
        d.text((x, pad), name, fill=(235, 235, 245, 255))
        x += cell + pad
    canvas.save(os.path.join(ROOT, "assets", "preview_enemies.png"))


def build_preview_map(tileset: Image.Image, sheets: dict) -> None:
    """Compone un pequeño pueblo para mostrar el aspecto del TileMap."""
    def tile(i):
        return tileset.crop((i * TILE, 0, i * TILE + TILE, TILE))

    GRASS, PATH, WATER, TREE, WALL, ROOF, DFLOOR, DWALL, CHEST, FLOW = range(10)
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

    def paste_char(sheet, dir_idx, col_x, row_y):
        frame = sheet.crop((1 * CW, dir_idx * CH, 1 * CW + CW, dir_idx * CH + CH))
        base.paste(frame, (col_x * TILE, row_y * TILE - (CH - TILE)), frame)

    paste_char(sheets["warrior"], 0, 12, 6)
    paste_char(sheets["mage"], 0, 11, 6)
    paste_char(sheets["monk"], 0, 13, 6)
    paste_char(sheets["villager"], 3, 8, 4)
    paste_char(sheets["king"], 0, 3, 3)

    out = scale(base, 3)
    out.convert("RGB").save(os.path.join(ROOT, "assets", "preview_map.png"))


def build_preview_backgrounds(battle: Image.Image, title: Image.Image) -> None:
    canvas = Image.new("RGBA", (BGW * 2 + 30, BGH * 2 + 50), (28, 24, 40, 255))
    d = ImageDraw.Draw(canvas)
    d.text((10, 8), "battle_cave", fill=(235, 235, 245, 255))
    canvas.paste(scale(battle, 2), (10, 28))
    d.text((10, BGH * 2 + 34), "title", fill=(235, 235, 245, 255))
    # título debajo requeriría más alto; lo ponemos al lado en 1x
    canvas2 = Image.new("RGBA", (BGW * 2 + 40, BGH + 40), (28, 24, 40, 255))
    d2 = ImageDraw.Draw(canvas2)
    d2.text((10, 6), "battle_cave", fill=(235, 235, 245, 255))
    canvas2.paste(battle, (10, 24))
    d2.text((BGW + 30, 6), "title", fill=(235, 235, 245, 255))
    canvas2.paste(title, (BGW + 30, 24))
    canvas2.save(os.path.join(ROOT, "assets", "preview_backgrounds.png"))


def main() -> None:
    for sub in ("characters", "enemies", "tiles", "backgrounds"):
        os.makedirs(os.path.join(ART, sub), exist_ok=True)

    sheets = {name: build_character_sheet(name) for name in CHAR_PALETTES}
    enemies = build_enemies()
    tileset = draw_tileset()
    tileset.save(os.path.join(ART, "tiles", "tileset.png"))

    battle_bg = build_battle_background()
    battle_bg.save(os.path.join(ART, "backgrounds", "battle_cave.png"))
    title_bg = build_title_background()
    title_bg.save(os.path.join(ART, "backgrounds", "title.png"))

    build_preview_characters(sheets)
    build_preview_enemies(enemies)
    build_preview_map(tileset, sheets)
    build_preview_backgrounds(battle_bg, title_bg)
    print("Assets generados en assets/art/ y previews en assets/preview_*.png")


if __name__ == "__main__":
    main()
