# ADR-0001 — Motor: Godot 4.6 con GDScript

- **Estado**: Aceptado
- **Fecha**: 2026-07-19

## Contexto

Se parte de cero para construir un JRPG 2D con combate ATB estilo Final Fantasy VI.
El repositorio ya fijaba Godot 4.6 como referencia de motor. Se necesita una base
que permita autoría fiable de contenido 2D, sea reproducible sin binarios propietarios
y mantenga los valores de juego fuera del código.

## Decisión

- **Motor**: Godot 4.6. **Lenguaje**: GDScript con tipado estático.
- **Render**: backend *GL Compatibility* (2D pixel-art, máxima compatibilidad de HW).
  Filtro de textura *Nearest* global para conservar el pixel nítido.
- **Arquitectura de escenas**: escenas `.tscn` **finas** (solo nodo raíz + script);
  todo el contenido (tilemap, UI, sprites, combate) se construye por código. Motivo:
  el proyecto se autoró sin un editor Godot disponible para regenerar archivos
  binarios (p. ej. `tile_map_data` empaquetado), por lo que minimizar el `.tscn`
  reduce el riesgo de corrupción.
- **Movimiento por rejilla** (tween celda a celda) en lugar de física: determinista,
  sin polígonos de colisión que autorar a mano.
- **TileSet construido en runtime** desde el atlas `assets/art/tiles/tileset.png`.
- **Datos externos (JSON)** en `data/` para balance, personajes, hechizos, objetos,
  enemigos, encuentros y mapas, cargados por el autoload `GameData`. Cumple el estándar
  del proyecto: los valores de juego son data-driven, nunca hardcodeados.
- **Arte**: pixel-art original generado por Python/Pillow (`tools/gen_assets.py`),
  evitando dependencias de terceros y problemas de licencia.

## Alternativas consideradas

- **`.tres`/`.tscn` con contenido completo**: más idiomático en Godot, pero frágil de
  autorar a mano sin el editor (referencias UID, datos binarios de TileMap). Descartado
  por riesgo de verificación.
- **Movimiento con `CharacterBody2D` + física de tiles**: requiere autorar colisiones
  de TileSet; se prefirió la rejilla por robustez y por encajar con el estilo JRPG.
- **Descargar un pack de sprites CC0**: el entorno de desarrollo bloquea las descargas
  (kenney.nl, opengameart, releases de GitHub → 403). Se optó por generar el arte.

## Consecuencias

- **+** Reproducible: `python3 tools/gen_assets.py && gen_maps.py` recrea todo el arte
  y los mapas; `validate.py` verifica coherencia de datos.
- **+** Ajustar balance/mapas no toca el código.
- **−** Al construir la UI por código se pierde la edición visual en el editor.
- **−** Sin un binario de Godot en el entorno, la verificación se apoya en `gdparse`
  (sintaxis), el validador de datos y previews PNG; la prueba de juego end-to-end la
  realiza el usuario en su Godot 4.6 local.
