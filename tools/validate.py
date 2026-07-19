#!/usr/bin/env python3
"""Validacion estatica del proyecto (sin Godot):
- JSON valido
- rutas res:// de sprites existen en disco
- referencias cruzadas: spells/items/enemies/encounters/mapas coherentes
- scripts referenciados por los .tscn existen
"""
from __future__ import annotations
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors: list[str] = []
warnings: list[str] = []


def err(m): errors.append(m)
def warn(m): warnings.append(m)


def load(path):
    full = os.path.join(ROOT, path)
    if not os.path.exists(full):
        err(f"falta archivo: {path}")
        return None
    try:
        with open(full, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        err(f"JSON invalido {path}: {e}")
        return None


def res_exists(res_path: str) -> bool:
    if not res_path.startswith("res://"):
        return False
    return os.path.exists(os.path.join(ROOT, res_path[len("res://"):]))


def main() -> int:
    spells = load("data/spells.json") or {}
    items = load("data/items.json") or {}
    enemies = load("data/enemies.json") or {}
    chars = load("data/characters.json") or {}
    enc = load("data/encounters.json") or {}
    load("data/balance.json")

    spell_ids = set(spells.keys())
    item_ids = set(items.keys())
    enemy_ids = set(enemies.keys())
    groups = enc.get("groups", {})

    # personajes: sprites + learnset
    for cid, c in chars.items():
        if not res_exists(c.get("sprite", "")):
            err(f"sprite de personaje inexistente ({cid}): {c.get('sprite')}")
        for entry in c.get("learnset", []):
            if entry.get("spell") not in spell_ids:
                err(f"{cid} aprende hechizo desconocido: {entry.get('spell')}")

    # enemigos: sprites + spells
    for eid, e in enemies.items():
        if not res_exists(e.get("sprite", "")):
            err(f"sprite de enemigo inexistente ({eid}): {e.get('sprite')}")
        for s in e.get("spells", []):
            if s not in spell_ids:
                err(f"enemigo {eid} usa hechizo desconocido: {s}")

    # grupos de encuentro -> enemigos validos
    for gid, group in groups.items():
        for e in group:
            if e not in enemy_ids:
                err(f"grupo {gid} referencia enemigo desconocido: {e}")

    # inventario inicial (en GameState.gd) -> items validos
    gs = open(os.path.join(ROOT, "src/autoload/GameState.gd"), encoding="utf-8").read()
    m = re.search(r"STARTING_INVENTORY\s*:=\s*\{([^}]*)\}", gs)
    if m:
        for key in re.findall(r'"([a-z_]+)"\s*:', m.group(1)):
            if key not in item_ids:
                err(f"inventario inicial usa item desconocido: {key}")

    # mapas
    map_ids = set()
    for fn in os.listdir(os.path.join(ROOT, "data/maps")):
        if fn.endswith(".json"):
            map_ids.add(fn[:-5])
    for mid in map_ids:
        mp = load(f"data/maps/{mid}.json")
        if mp is None:
            continue
        w, h = mp["width"], mp["height"]
        if len(mp["tiles"]) != h:
            err(f"mapa {mid}: filas {len(mp['tiles'])} != height {h}")
        for r, row in enumerate(mp["tiles"]):
            if len(row) != w:
                err(f"mapa {mid} fila {r}: ancho {len(row)} != width {w}")
        for ex in mp.get("exits", []):
            if ex["to_map"] not in map_ids:
                err(f"mapa {mid}: salida a mapa inexistente {ex['to_map']}")
        for npc in mp.get("npcs", []):
            if not res_exists("res://assets/art/characters/%s.png" % npc.get("sprite")):
                err(f"mapa {mid}: sprite NPC inexistente {npc.get('sprite')}")
        for ch in mp.get("chests", []):
            if ch["item"] not in item_ids:
                err(f"mapa {mid}: cofre con item desconocido {ch['item']}")
        boss = mp.get("boss")
        if boss and boss.get("group") not in groups:
            err(f"mapa {mid}: jefe con grupo desconocido {boss.get('group')}")
        for eg in mp.get("encounter", {}).get("groups", []):
            if eg not in groups:
                err(f"mapa {mid}: encuentro con grupo desconocido {eg}")

    # .tscn -> scripts existen
    for fn in os.listdir(os.path.join(ROOT, "scenes")):
        if fn.endswith(".tscn"):
            txt = open(os.path.join(ROOT, "scenes", fn), encoding="utf-8").read()
            for path in re.findall(r'path="(res://[^"]+\.gd)"', txt):
                if not res_exists(path):
                    err(f"{fn}: script inexistente {path}")

    print("=== VALIDACION ===")
    for w in warnings:
        print("WARN:", w)
    if errors:
        for e in errors:
            print("ERROR:", e)
        print(f"\n{len(errors)} error(es).")
        return 1
    print("OK: datos, rutas y referencias cruzadas coherentes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
