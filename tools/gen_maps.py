#!/usr/bin/env python3
"""Genera los mapas del juego como JSON (data/maps/*.json).

Tile index -> significado (coincide con el atlas de assets/art/tiles/tileset.png):
0 grass  1 path  2 water  3 tree  4 house_wall  5 house_roof
6 dungeon_floor  7 dungeon_wall  8 chest  9 flowers
"""
from __future__ import annotations
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "maps")
os.makedirs(OUT, exist_ok=True)

GRASS, PATH, WATER, TREE, WALL, ROOF, DFLOOR, DWALL, CHEST, FLOW = range(10)
SOLID = {WATER, TREE, WALL, ROOF, DWALL, CHEST}
ENCOUNTER_TILES = {GRASS, FLOW, DFLOOR}


def town() -> dict:
    W, H = 22, 16
    g = [[GRASS for _ in range(W)] for _ in range(H)]

    def box(x0, y0, x1, y1, t):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = t

    # borde de agua arriba/abajo en esquinas
    box(0, 0, 1, 1, WATER); box(W - 2, 0, W - 1, 1, WATER)
    box(0, H - 2, 1, H - 1, WATER); box(W - 2, H - 2, W - 1, H - 1, WATER)
    # arboles dispersos en el borde
    for (x, y) in [(5, 0), (11, 0), (17, 0), (0, 6), (0, 10), (21, 5), (21, 11),
                    (4, 14), (16, 15), (9, 1), (13, 14)]:
        g[y][x] = TREE
    # flores
    for (x, y) in [(3, 3), (13, 2), (18, 8), (6, 11), (10, 9), (15, 12)]:
        g[y][x] = FLOW

    # casas (roof arriba, wall debajo)
    def house(x, y):
        g[y][x] = ROOF; g[y][x + 1] = ROOF; g[y][x + 2] = ROOF
        g[y + 1][x] = WALL; g[y + 1][x + 1] = WALL; g[y + 1][x + 2] = WALL

    house(6, 2)     # casa norte
    house(15, 2)    # casa noreste
    house(3, 11)    # casa suroeste

    # camino principal en cruz
    for x in range(3, 19):
        g[7][x] = PATH
    for y in range(4, 14):
        g[y][11] = PATH
    # ramal a la entrada de la cueva (abajo)
    for y in range(9, 14):
        g[y][11] = PATH
    g[13][11] = PATH

    # entrada de la cueva (dungeon wall como boca) en el borde inferior
    g[14][11] = DWALL  # cave mouth (solido visual, exit via tile debajo)
    g[13][11] = PATH

    return {
        "id": "town",
        "name": "Aldea de Verdemar",
        "width": W, "height": H,
        "tiles": g,
        "solid": sorted(SOLID),
        "spawn": [11, 12],
        "encounter": {"rate": 0.0, "groups": []},
        "npcs": [
            {"x": 8, "y": 5, "sprite": "king", "dir": "down", "name": "Rey Aldric",
             "lines": [
                 "Rey Aldric: Los Cristales de Aether se han oscurecido...",
                 "Rey Aldric: Un Guardian corrupto acecha en la cueva del sur.",
                 "Rey Aldric: Kael, confio en ti y tus companeros. ¡Id!"]},
            {"x": 15, "y": 9, "sprite": "villager", "dir": "left", "name": "Aldeana",
             "lines": [
                 "Aldeana: ¿Vas a la cueva? ¡Ten cuidado con los monstruos!",
                 "Aldeana: Usa POCIONES para curarte durante la batalla."]},
            {"x": 5, "y": 8, "sprite": "villager", "dir": "right", "name": "Anciano",
             "lines": [
                 "Anciano: Lyra domina la magia. Pulsa MAGIA en combate.",
                 "Anciano: La barra ATB decide cuando puede actuar cada heroe."]},
        ],
        "exits": [
            {"x": 11, "y": 13, "to_map": "dungeon", "to_spawn": [8, 2],
             "prompt": "Entrar a la Cueva de Cristal"},
        ],
        "boss": None,
    }


def dungeon() -> dict:
    W, H = 18, 20
    g = [[DWALL for _ in range(W)] for _ in range(H)]

    def carve(x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g[y][x] = DFLOOR

    # sala de entrada
    carve(6, 1, 10, 4)
    # pasillo vertical
    carve(7, 4, 9, 10)
    # sala central
    carve(3, 8, 14, 12)
    # pasillos laterales
    carve(2, 10, 5, 11)
    carve(12, 10, 15, 11)
    # pasillo a sala del jefe
    carve(7, 12, 9, 15)
    # sala del jefe
    carve(4, 15, 13, 18)

    # cofre (tesoro) en sala lateral derecha
    g[10][15] = CHEST
    # cofre/altar del jefe: usamos CHEST como marcador visual del jefe
    boss_tile = [8, 16]

    return {
        "id": "dungeon",
        "name": "Cueva de Cristal",
        "width": W, "height": H,
        "tiles": g,
        "solid": sorted(SOLID - {CHEST}) + [DWALL],  # chest transitable-adyacente
        "spawn": [8, 2],
        "encounter": {"rate": 0.11,
                      "groups": ["slime1", "slime2", "bat1", "mixed", "skel", "skel_slime"]},
        "npcs": [],
        "exits": [
            {"x": 8, "y": 1, "to_map": "town", "to_spawn": [11, 12],
             "prompt": "Volver a la aldea"},
        ],
        "chests": [
            {"x": 15, "y": 10, "item": "pocion", "count": 3,
             "text": "Encontraste 3 Pociones."},
        ],
        "boss": {"tile": boss_tile, "group": "boss", "flag": "boss_defeated",
                 "intro": "¡El Guardian de Cristal corrupto bloquea el altar!",
                 "victory": "El Guardian se disipa. Los Cristales recuperan su luz. ¡Victoria!"},
    }


def main() -> None:
    for m in (town(), dungeon()):
        path = os.path.join(OUT, m["id"] + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(m, f, ensure_ascii=False, indent=1)
        print("escrito", path)


if __name__ == "__main__":
    main()
