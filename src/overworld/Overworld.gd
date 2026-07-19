extends Node2D
## Exploracion por rejilla: dibuja el mapa, mueve al jugador celda a celda,
## gestiona NPCs/dialogos, cofres, salidas, encuentros aleatorios y el jefe.

const TILE := 16
const MOVE_TIME := 0.14
# Filas de la hoja de sprites: down, up, left, right (ver tools/gen_assets.py)
const DIR_ROW := {"down": 0, "up": 1, "left": 2, "right": 3}
const DIR_VEC := {
	"down": Vector2i(0, 1), "up": Vector2i(0, -1),
	"left": Vector2i(-1, 0), "right": Vector2i(1, 0),
}

var _map: Dictionary
var _tiles: Array
var _w: int
var _h: int
var _solid: Dictionary = {}      ## int tile -> true
var _npc_cells: Dictionary = {}  ## Vector2i -> npc dict
var _boss: Variant = null

var _player: Sprite2D
var _cell: Vector2i
var _facing: String = "down"
var _moving: bool = false
var _locked: bool = false
var _step_parity: int = 0

var _ui_layer: CanvasLayer
var _theme: Theme

signal _dialogue_advance


func _ready() -> void:
	_theme = UITheme.build()
	_map = GameData.load_map(GameState.current_map)
	_tiles = _map.get("tiles", [])
	_w = int(_map.get("width", 0))
	_h = int(_map.get("height", 0))
	for t in _map.get("solid", []):
		_solid[int(t)] = true
	_boss = _map.get("boss", null)

	_build_tilemap()
	_build_npcs()

	var spawn: Vector2i = GameState.pending_spawn
	if spawn == Vector2i.ZERO:
		var sp: Array = _map.get("spawn", [1, 1])
		spawn = Vector2i(int(sp[0]), int(sp[1]))
	GameState.pending_spawn = Vector2i.ZERO
	_build_player(spawn)
	_build_ui()

	_locked = true
	await get_tree().process_frame
	await _handle_return_from_battle()
	_locked = false


func _build_tilemap() -> void:
	var tml := TileMapLayer.new()
	var ts := TileSet.new()
	ts.tile_size = Vector2i(TILE, TILE)
	var src := TileSetAtlasSource.new()
	src.texture = load("res://assets/art/tiles/tileset.png")
	src.texture_region_size = Vector2i(TILE, TILE)
	for i in 10:
		src.create_tile(Vector2i(i, 0))
	var sid := ts.add_source(src)
	tml.tile_set = ts
	add_child(tml)
	for y in _tiles.size():
		var row: Array = _tiles[y]
		for x in row.size():
			tml.set_cell(Vector2i(x, y), sid, Vector2i(int(row[x]), 0))


func _make_actor_sprite(sheet_path: String) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load(sheet_path)
	s.hframes = 3
	s.vframes = 4
	s.centered = false
	s.offset = Vector2(0, -(24 - TILE))
	s.frame = DIR_ROW["down"] * 3 + 1
	return s


func _build_player(cell: Vector2i) -> void:
	_cell = cell
	var kael: CharacterData = GameData.get_character("kael")
	_player = _make_actor_sprite(kael.sprite_path)
	_player.position = Vector2(cell.x * TILE, cell.y * TILE)
	_player.z_index = 10
	add_child(_player)

	var cam := Camera2D.new()
	cam.zoom = Vector2(3, 3)
	cam.position_smoothing_enabled = true
	cam.position_smoothing_speed = 8.0
	_player.add_child(cam)
	cam.make_current()


func _build_npcs() -> void:
	for npc in _map.get("npcs", []):
		var cell := Vector2i(int(npc["x"]), int(npc["y"]))
		var spr := _make_actor_sprite("res://assets/art/characters/%s.png" % npc.get("sprite", "villager"))
		spr.position = Vector2(cell.x * TILE, cell.y * TILE)
		spr.frame = DIR_ROW.get(npc.get("dir", "down"), 0) * 3 + 1
		spr.z_index = 9
		add_child(spr)
		_npc_cells[cell] = npc


func _build_ui() -> void:
	_ui_layer = CanvasLayer.new()
	_ui_layer.layer = 10
	add_child(_ui_layer)


# ---------------------------------------------------------------------------
# Movimiento
# ---------------------------------------------------------------------------
func _process(_delta: float) -> void:
	if _locked or _moving:
		return
	var dir := ""
	if Input.is_action_pressed("move_up"): dir = "up"
	elif Input.is_action_pressed("move_down"): dir = "down"
	elif Input.is_action_pressed("move_left"): dir = "left"
	elif Input.is_action_pressed("move_right"): dir = "right"
	if dir != "":
		_try_move(dir)


func _try_move(dir: String) -> void:
	_facing = dir
	var target: Vector2i = _cell + DIR_VEC[dir]
	_set_frame(0 if _step_parity == 0 else 2)
	if not _is_walkable(target):
		return
	_moving = true
	var old: Vector2i = _cell
	_cell = target
	_step_parity = 1 - _step_parity
	var tw := create_tween()
	tw.tween_property(_player, "position", Vector2(target.x * TILE, target.y * TILE), MOVE_TIME)
	await tw.finished
	_set_frame(1)
	_moving = false
	await _on_entered(target, old)


func _set_frame(col: int) -> void:
	_player.frame = DIR_ROW[_facing] * 3 + col


func _is_walkable(cell: Vector2i) -> bool:
	if cell.x < 0 or cell.y < 0 or cell.x >= _w or cell.y >= _h:
		return false
	if _solid.has(int(_tiles[cell.y][cell.x])):
		return false
	if _npc_cells.has(cell):
		return false
	return true


func _on_entered(cell: Vector2i, prev: Vector2i) -> void:
	# Salidas
	for ex in _map.get("exits", []):
		if cell == Vector2i(int(ex["x"]), int(ex["y"])):
			_locked = true
			SceneManager.goto_map(ex["to_map"], Vector2i(int(ex["to_spawn"][0]), int(ex["to_spawn"][1])))
			return
	# Cofres
	for chest in _map.get("chests", []):
		if cell == Vector2i(int(chest["x"]), int(chest["y"])):
			var key := "chest_%s_%d_%d" % [GameState.current_map, cell.x, cell.y]
			if not GameState.has_flag(key):
				GameState.set_flag(key)
				GameState.add_item(chest["item"], int(chest.get("count", 1)))
				await show_dialogue([chest.get("text", "Encontraste un objeto.")])
			return
	# Jefe
	if _boss != null and cell == Vector2i(int(_boss["tile"][0]), int(_boss["tile"][1])) \
			and not GameState.has_flag(_boss["flag"]):
		await show_dialogue([_boss.get("intro", "¡Un jefe aparece!")])
		_locked = true
		GameState.pending_boss_flag = _boss["flag"]
		SceneManager.start_battle(_group_enemy_ids(_boss["group"]), true, prev)
		return
	# Encuentro aleatorio
	var enc: Dictionary = _map.get("encounter", {})
	var rate: float = float(enc.get("rate", 0.0))
	if rate > 0.0 and randf() < rate:
		var groups: Array = enc.get("groups", [])
		if not groups.is_empty():
			var gid: String = groups[randi() % groups.size()]
			_locked = true
			SceneManager.start_battle(_group_enemy_ids(gid), false, prev)


func _group_enemy_ids(group_id: String) -> Array:
	return GameData.get_group(group_id).duplicate()


# ---------------------------------------------------------------------------
# Interaccion / dialogo / menu
# ---------------------------------------------------------------------------
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact") or event.is_action_pressed("ui_accept"):
		if _locked:
			_dialogue_advance.emit()
		elif not _moving:
			_try_interact()
	elif event.is_action_pressed("menu") and not _locked and not _moving:
		_open_pause_menu()


func _try_interact() -> void:
	var front: Vector2i = _cell + DIR_VEC[_facing]
	if _npc_cells.has(front):
		var npc: Dictionary = _npc_cells[front]
		show_dialogue(npc.get("lines", ["..."]))


func show_dialogue(lines: Array) -> void:
	_locked = true
	var panel := PanelContainer.new()
	panel.theme = _theme
	panel.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	panel.offset_left = 16
	panel.offset_right = -16
	panel.offset_top = -96
	panel.offset_bottom = -16
	var label := Label.new()
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	panel.add_child(label)
	_ui_layer.add_child(panel)
	for line in lines:
		label.text = str(line) + "\n\n[ Enter / Espacio ]"
		await _dialogue_advance
	panel.queue_free()
	await get_tree().process_frame
	_locked = false


func _open_pause_menu() -> void:
	_locked = true
	var panel := PanelContainer.new()
	panel.theme = _theme
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.position = Vector2(80, 40)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 4)
	panel.add_child(vb)
	var title := Label.new()
	title.text = "— ESTADO —   Oro: %d" % GameState.gold
	vb.add_child(title)
	for h in GameState.party:
		var l := Label.new()
		l.text = "%s Lv%d  PV %d/%d  PM %d/%d" % [
			h.data.name, h.level, h.cur_hp, h.max_hp(), h.cur_mp, h.max_mp()]
		vb.add_child(l)
	var inv := Label.new()
	var parts: Array[String] = []
	for id in GameState.owned_items():
		var it: ItemData = GameData.get_item(id)
		if it != null:
			parts.append("%s x%d" % [it.name, GameState.item_count(id)])
	inv.text = "Objetos: " + (", ".join(parts) if not parts.is_empty() else "(ninguno)")
	inv.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	inv.custom_minimum_size = Vector2(240, 0)
	vb.add_child(inv)
	var hint := Label.new()
	hint.text = "\n[ X / Esc para cerrar ]"
	vb.add_child(hint)
	_ui_layer.add_child(panel)

	while true:
		await get_tree().process_frame
		if Input.is_action_just_pressed("menu") or Input.is_action_just_pressed("ui_cancel"):
			break
	panel.queue_free()
	await get_tree().process_frame
	_locked = false


func _handle_return_from_battle() -> void:
	if GameState.pending_is_boss and GameState.battle_result == "win":
		GameState.pending_is_boss = false
		if _boss != null:
			await show_dialogue([_boss.get("victory", "¡Victoria!")])
	GameState.pending_is_boss = false
	GameState.battle_result = ""
