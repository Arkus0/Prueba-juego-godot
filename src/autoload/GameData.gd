extends Node
## Autoload. Carga y expone toda la configuracion externa (data/*.json).
## Debe ir PRIMERO en el orden de autoloads.

var balance: Dictionary = {}
var spells: Dictionary = {}       ## id -> SpellData
var items: Dictionary = {}        ## id -> ItemData
var enemies: Dictionary = {}      ## id -> EnemyData
var characters: Dictionary = {}   ## id -> CharacterData
var encounter_groups: Dictionary = {}  ## id -> Array[String] (enemy ids)

func _ready() -> void:
	_register_input()
	balance = _load_json("res://data/balance.json")
	var raw_spells: Dictionary = _load_json("res://data/spells.json")
	for sid in raw_spells:
		spells[sid] = SpellData.from_dict(sid, raw_spells[sid])
	var raw_items: Dictionary = _load_json("res://data/items.json")
	for iid in raw_items:
		items[iid] = ItemData.from_dict(iid, raw_items[iid])
	var raw_enemies: Dictionary = _load_json("res://data/enemies.json")
	for eid in raw_enemies:
		enemies[eid] = EnemyData.from_dict(eid, raw_enemies[eid])
	var raw_chars: Dictionary = _load_json("res://data/characters.json")
	for cid in raw_chars:
		characters[cid] = CharacterData.from_dict(cid, raw_chars[cid])
	var enc: Dictionary = _load_json("res://data/encounters.json")
	encounter_groups = enc.get("groups", {})

## Registra las acciones de entrada por codigo (evita serializar el InputMap
## en project.godot, mas fragil de editar a mano).
func _register_input() -> void:
	_add_action("move_up", [KEY_UP, KEY_W])
	_add_action("move_down", [KEY_DOWN, KEY_S])
	_add_action("move_left", [KEY_LEFT, KEY_A])
	_add_action("move_right", [KEY_RIGHT, KEY_D])
	_add_action("interact", [KEY_ENTER, KEY_KP_ENTER, KEY_SPACE, KEY_Z])
	_add_action("menu", [KEY_ESCAPE, KEY_X])

func _add_action(action_name: String, keys: Array) -> void:
	if InputMap.has_action(action_name):
		InputMap.action_erase_events(action_name)
	else:
		InputMap.add_action(action_name)
	for k in keys:
		var ev := InputEventKey.new()
		ev.physical_keycode = k
		InputMap.action_add_event(action_name, ev)

func _load_json(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		push_error("GameData: no existe " + path)
		return {}
	var f := FileAccess.open(path, FileAccess.READ)
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	if parsed == null:
		push_error("GameData: JSON invalido en " + path)
		return {}
	return parsed

func get_spell(id: String) -> SpellData:
	return spells.get(id, null)

func get_item(id: String) -> ItemData:
	return items.get(id, null)

func get_enemy(id: String) -> EnemyData:
	return enemies.get(id, null)

func get_character(id: String) -> CharacterData:
	return characters.get(id, null)

## Devuelve los ids de enemigos de un grupo de encuentro.
func get_group(group_id: String) -> Array:
	return encounter_groups.get(group_id, [])

## Carga un mapa (data/maps/<id>.json).
func load_map(map_id: String) -> Dictionary:
	var data: Variant = _load_json("res://data/maps/%s.json" % map_id)
	return data if data is Dictionary else {}
