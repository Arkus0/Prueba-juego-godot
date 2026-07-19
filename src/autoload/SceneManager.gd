extends Node
## Autoload. Cambios de escena con fundido y orquestacion overworld <-> batalla.

const TITLE_SCENE := "res://scenes/Title.tscn"
const OVERWORLD_SCENE := "res://scenes/Overworld.tscn"
const BATTLE_SCENE := "res://scenes/Battle.tscn"
const GAMEOVER_SCENE := "res://scenes/GameOver.tscn"

var _fade: ColorRect
var _busy: bool = false

func _ready() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 128
	add_child(layer)
	_fade = ColorRect.new()
	_fade.color = Color(0, 0, 0, 0)
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_fade)

func _fade_to(alpha: float, dur: float = 0.35) -> void:
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", alpha, dur)
	await tw.finished

func _change(path: String) -> void:
	if _busy:
		return
	_busy = true
	await _fade_to(1.0)
	get_tree().change_scene_to_file(path)
	await get_tree().process_frame
	await _fade_to(0.0)
	_busy = false

func goto_title() -> void:
	_change(TITLE_SCENE)

func goto_map(map_id: String, spawn: Vector2i) -> void:
	GameState.current_map = map_id
	GameState.pending_spawn = spawn
	_change(OVERWORLD_SCENE)

## Inicia una batalla. return_pos = celda donde reaparecera el jugador al volver.
func start_battle(enemy_ids: Array, is_boss: bool, return_pos: Vector2i) -> void:
	GameState.pending_encounter = enemy_ids
	GameState.pending_is_boss = is_boss
	GameState.return_position = return_pos
	GameState.battle_result = ""
	_change(BATTLE_SCENE)

func return_to_overworld() -> void:
	GameState.pending_spawn = GameState.return_position
	_change(OVERWORLD_SCENE)

func goto_game_over() -> void:
	_change(GAMEOVER_SCENE)
