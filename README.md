# Cristales de Aether

Un **JRPG por turnos con sistema de combate ATB** al estilo de *Final Fantasy VI*,
hecho con **Godot 4.6** y GDScript. Este repositorio contiene un **vertical slice
jugable**: explora una aldea, habla con NPCs, entra en una cueva con encuentros
aleatorios y derrota al Guardián de Cristal en un combate ATB completo.

> Juego **original**. No utiliza marcas, personajes, música ni recursos de Final
> Fantasy. Todo el arte es pixel-art generado por código (ver `tools/`).

![Vista previa del mapa](assets/preview_map.png)

## Cómo ejecutar

1. Instala **Godot 4.6** (https://godotengine.org/download).
2. Abre Godot → *Importar* → selecciona el archivo `project.godot` de este repo.
   - Godot importará los PNG automáticamente la primera vez.
3. Pulsa **F5** (o el botón ▶) para jugar. La escena principal es `scenes/Title.tscn`.

## Controles

| Acción | Teclas |
|--------|--------|
| Mover | Flechas / WASD |
| Confirmar / Hablar / Avanzar diálogo | Enter · Espacio · Z |
| Menú de estado / Cancelar | Esc · X |

En combate, navega los menús con las flechas, confirma con Enter y cancela con Esc/X.

## Qué incluye el vertical slice

- **Pantalla de título** y flujo de nueva partida.
- **Exploración por rejilla** con cámara que sigue al héroe, colisiones, NPCs con
  diálogo, cofres y transiciones entre mapas (aldea ↔ cueva).
- **Encuentros aleatorios** por pasos en la cueva.
- **Combate ATB estilo FFVI**: barras ATB que se llenan según la velocidad,
  party de 3 (Kael/guerrero, Lyra/maga, Boro/monje), menú de comandos
  **Atacar · Magia · Objeto · Defender · Huir**, magia con PM, objetos, debilidades
  elementales, críticos, victoria con EXP/oro y subida de nivel, y Game Over.
- **Jefe**: el Guardián de Cristal al final de la cueva.
- **Menú de estado** con PV/PM/nivel y objetos.
- **Ventanas azules** estilo 16-bit (tema construido por código).

## Estructura del proyecto

```
project.godot            Configuración, autoloads, render GL Compatibility
scenes/                  Escenas raíz (Title, Overworld, Battle, GameOver) — finas
src/
  autoload/              GameData (JSON), GameState (party/inventario), SceneManager
  data/                  CharacterData, EnemyData, SpellData, ItemData, Hero, Battler
  overworld/             Overworld.gd (tilemap, movimiento, encuentros, diálogos)
  battle/                Battle.gd (ATB), DamageFormula, BattleAI
  ui/                    UITheme, TitleScreen, GameOver
data/                    Config externa data-driven: balance, spells, items,
                         enemies, characters, encounters y maps/*.json
assets/art/              Sprites pixel-art (personajes, enemigos, tiles)
tools/                   Generadores (assets, mapas) y validador
```

Casi todo el contenido se construye **por código** y los datos de juego viven en
JSON externos (`data/`), de modo que balance, hechizos, enemigos y mapas se ajustan
sin tocar el código.

## Regenerar arte y mapas

Requiere Python 3 con Pillow (`pip install Pillow`):

```bash
python3 tools/gen_assets.py   # sprites y previews en assets/
python3 tools/gen_maps.py     # data/maps/town.json y dungeon.json
python3 tools/validate.py     # valida JSON, rutas y referencias cruzadas
```

## Documentación

- Diseño del combate: `design/gdd/combat-atb.md`
- Decisión de motor: `docs/architecture/ADR-0001-engine-godot.md`

## Créditos

Arte, código y diseño generados en este repositorio. Motor: Godot Engine (MIT).
