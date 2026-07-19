extends Control
## Sistema de combate por turnos ATB estilo FFVI (todo construido por codigo).
## Party a la derecha, enemigos a la izquierda, ventanas azules abajo.

const NEAREST := CanvasItem.TEXTURE_FILTER_NEAREST

var _atb_max: float
var _atb_speed: float

var _party: Array[Battler] = []
var _enemies: Array[Battler] = []
var _all: Array[Battler] = []
var _sprite_of: Dictionary = {}   ## Battler -> TextureRect

var _ended: bool = false
var _active_turn: bool = false

# UI
var _theme: Theme
var _sprite_holder: Control
var _message: Label
var _cmd_panel: PanelContainer
var _cmd_box: VBoxContainer
var _status_rows: Array = []      ## [{hp, mp, atb, hpl} ...] alineado con _party

# menu
signal _choice(value: int)
var _menu_active: bool = false
var _menu_allow_cancel: bool = false


func _ready() -> void:
	_theme = UITheme.build()
	theme = _theme
	_atb_max = float(GameData.balance.get("atb_max", 100.0))
	_atb_speed = float(GameData.balance.get("atb_speed", 2.6))
	set_anchors_preset(Control.PRESET_FULL_RECT)

	var bg := ColorRect.new()
	bg.color = Color(0.05, 0.06, 0.14)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)

	# Fondo pintado de la Cueva de Cristal (320x180 escalado x2, pixel-perfect)
	var bg_art := TextureRect.new()
	bg_art.texture = load("res://assets/art/backgrounds/battle_cave.png")
	bg_art.texture_filter = NEAREST
	bg_art.stretch_mode = TextureRect.STRETCH_SCALE
	bg_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg_art.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg_art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg_art)

	_sprite_holder = Control.new()
	_sprite_holder.set_anchors_preset(Control.PRESET_FULL_RECT)
	_sprite_holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_sprite_holder)

	_build_combatants()
	_build_status_panel()
	_build_message()
	_build_command_panel()

	_set_message("¡Comienza la batalla!")


# ---------------------------------------------------------------------------
# Construccion
# ---------------------------------------------------------------------------
func _build_combatants() -> void:
	# Enemigos
	var ids: Array = GameState.pending_encounter
	var name_counts: Dictionary = {}
	for i in ids.size():
		var ed: EnemyData = GameData.get_enemy(str(ids[i]))
		if ed == null:
			continue
		var eb := Battler.from_enemy(ed)
		# nombres unicos si hay repetidos (A, B, C)
		name_counts[ed.name] = int(name_counts.get(ed.name, 0)) + 1
		var total := 0
		for j in ids: if str(j) == ed.id: total += 1
		if total > 1:
			eb.name = "%s %s" % [ed.name, char(64 + int(name_counts[ed.name]))]
		_enemies.append(eb)
		var etr := _make_texture_rect(load(ed.sprite_path))
		etr.scale = Vector2(3, 3)
		etr.position = Vector2(60 + i * 70, 70 + (i % 2) * 44)
		_sprite_holder.add_child(etr)
		_sprite_of[eb] = etr

	# Party
	for k in GameState.party.size():
		var h: Hero = GameState.party[k]
		var pb := Battler.from_hero(h)
		_party.append(pb)
		var atlas := AtlasTexture.new()
		atlas.atlas = load(h.data.sprite_path)
		atlas.region = Rect2(1 * 16, 2 * 24, 16, 24)  # fila "left", frame idle
		var ptr := _make_texture_rect(atlas)
		ptr.scale = Vector2(3, 3)
		# formación en diagonal (estilo FFVI) para que no se solapen en vertical
		ptr.position = Vector2(440 + k * 18, 56 + k * 60)
		if not pb.is_alive():
			ptr.modulate = Color(0.4, 0.4, 0.4, 0.6)
		_sprite_holder.add_child(ptr)
		_sprite_of[pb] = ptr

	_all = []
	_all.append_array(_enemies)
	_all.append_array(_party)


func _make_texture_rect(tex: Texture2D) -> TextureRect:
	var tr := TextureRect.new()
	tr.texture = tex
	tr.texture_filter = NEAREST
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tr.size = tex.get_size()
	return tr


func _build_status_panel() -> void:
	var panel := PanelContainer.new()
	panel.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
	panel.offset_left = 200
	panel.offset_right = -8
	panel.offset_top = -110
	panel.offset_bottom = -8
	add_child(panel)
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 4)
	panel.add_child(grid)

	for i in _party.size():
		var b: Battler = _party[i]
		var nm := Label.new()
		nm.text = b.name
		nm.custom_minimum_size = Vector2(70, 0)
		grid.add_child(nm)
		var hpl := Label.new()
		hpl.text = _hp_text(b)
		hpl.custom_minimum_size = Vector2(120, 0)
		grid.add_child(hpl)
		var mp := _make_bar(b.max_mp, Color(0.4, 0.6, 1.0))
		mp.value = b.cur_mp
		grid.add_child(mp)
		var atb := _make_bar(_atb_max, Color(1.0, 0.85, 0.3))
		grid.add_child(atb)
		_status_rows.append({"hp": null, "mp": mp, "atb": atb, "hpl": hpl})


func _make_bar(maxv: float, color: Color) -> ProgressBar:
	var pb := ProgressBar.new()
	pb.max_value = maxv
	pb.show_percentage = false
	pb.custom_minimum_size = Vector2(90, 12)
	var fill := StyleBoxFlat.new()
	fill.bg_color = color
	fill.set_corner_radius_all(2)
	pb.add_theme_stylebox_override("fill", fill)
	return pb


func _hp_text(b: Battler) -> String:
	return "PV %d/%d" % [b.cur_hp, b.max_hp]


func _build_message() -> void:
	var panel := PanelContainer.new()
	panel.set_anchors_preset(Control.PRESET_TOP_WIDE)
	panel.offset_left = 8
	panel.offset_right = -8
	panel.offset_top = 8
	panel.offset_bottom = 44
	add_child(panel)
	_message = Label.new()
	_message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	panel.add_child(_message)


func _build_command_panel() -> void:
	_cmd_panel = PanelContainer.new()
	_cmd_panel.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_cmd_panel.offset_left = 8
	_cmd_panel.offset_top = -170
	_cmd_panel.offset_bottom = -8
	_cmd_panel.custom_minimum_size = Vector2(180, 0)
	_cmd_panel.visible = false
	add_child(_cmd_panel)
	_cmd_box = VBoxContainer.new()
	_cmd_box.add_theme_constant_override("separation", 2)
	_cmd_panel.add_child(_cmd_box)


func _set_message(text: String) -> void:
	_message.text = text


# ---------------------------------------------------------------------------
# Bucle ATB
# ---------------------------------------------------------------------------
func _process(delta: float) -> void:
	if _ended or _active_turn:
		return
	for b in _all:
		if b.is_alive():
			b.atb = minf(_atb_max, b.atb + b.speed * _atb_speed * delta)
	_update_atb_bars()

	var actor: Battler = null
	for b in _all:
		if b.is_alive() and b.atb >= _atb_max:
			actor = b
			break
	if actor != null:
		_active_turn = true
		_take_turn(actor)


func _update_atb_bars() -> void:
	for i in _party.size():
		var b: Battler = _party[i]
		_status_rows[i]["atb"].value = b.atb if b.is_alive() else 0.0


func _refresh_status() -> void:
	for i in _party.size():
		var b: Battler = _party[i]
		_status_rows[i]["hpl"].text = _hp_text(b)
		_status_rows[i]["mp"].value = b.cur_mp
		var spr: TextureRect = _sprite_of[b]
		spr.modulate = Color(1, 1, 1, 1) if b.is_alive() else Color(0.4, 0.4, 0.4, 0.6)


func _take_turn(actor: Battler) -> void:
	actor.defending = false
	var action: Dictionary
	if actor.is_player:
		action = await _get_player_action(actor)
	else:
		_set_message("%s se prepara..." % actor.name)
		await _wait(0.35)
		action = BattleAI.choose(actor, _party)
	await _execute(actor, action)
	actor.atb = 0.0
	_refresh_status()
	if _check_end():
		return
	_active_turn = false


# ---------------------------------------------------------------------------
# Seleccion del jugador
# ---------------------------------------------------------------------------
func _get_player_action(actor: Battler) -> Dictionary:
	while true:
		_set_message("%s  ¿que hara?" % actor.name)
		var cmd: int = await _menu(["Atacar", "Magia", "Objeto", "Defender", "Huir"], false)
		match cmd:
			0:
				var tgt: Battler = await _choose_target(_living(_enemies))
				if tgt == null: continue
				return {"type": "attack", "target": tgt}
			1:
				var res: Dictionary = await _choose_spell(actor)
				if res.is_empty(): continue
				return res
			2:
				var res: Dictionary = await _choose_item()
				if res.is_empty(): continue
				return res
			3:
				return {"type": "defend"}
			4:
				return {"type": "flee"}
	return {"type": "defend"}


func _choose_spell(actor: Battler) -> Dictionary:
	if actor.spells.is_empty():
		_set_message("%s no conoce hechizos." % actor.name)
		await _wait(0.6)
		return {}
	var labels: Array = []
	var disabled: Array = []
	for sid in actor.spells:
		var sp: SpellData = GameData.get_spell(sid)
		labels.append("%s (PM %d)" % [sp.name, sp.mp_cost])
		disabled.append(actor.cur_mp < sp.mp_cost)
	var si: int = await _menu(labels, true, disabled)
	if si < 0:
		return {}
	var spell: SpellData = GameData.get_spell(actor.spells[si])
	if spell.target == "enemy":
		var tgt: Battler = await _choose_target(_living(_enemies))
		if tgt == null: return {}
		return {"type": "magic", "spell": spell.id, "target": tgt}
	elif spell.target == "ally":
		var tgt: Battler = await _choose_target(_living(_party))
		if tgt == null: return {}
		return {"type": "magic", "spell": spell.id, "target": tgt}
	else:  # all_allies
		return {"type": "magic", "spell": spell.id, "targets": _living(_party)}


func _choose_item() -> Dictionary:
	var ids := GameState.owned_items()
	if ids.is_empty():
		_set_message("No hay objetos.")
		await _wait(0.6)
		return {}
	var labels: Array = []
	for id in ids:
		var it: ItemData = GameData.get_item(id)
		labels.append("%s x%d" % [it.name, GameState.item_count(id)])
	var ii: int = await _menu(labels, true)
	if ii < 0:
		return {}
	var item: ItemData = GameData.get_item(ids[ii])
	var tgt: Battler = null
	match item.target:
		"enemy":
			tgt = await _choose_target(_living(_enemies))
		"ally":
			tgt = await _choose_target(_living(_party))
		"ally_dead":
			tgt = await _choose_target(_dead(_party))
	if tgt == null:
		return {}
	return {"type": "item", "item": item.id, "target": tgt}


func _choose_target(options: Array[Battler]) -> Battler:
	if options.is_empty():
		return null
	var labels: Array = []
	for b in options:
		labels.append(b.name)
	var idx: int = await _menu(labels, true)
	if idx < 0:
		return null
	return options[idx]


# ---------------------------------------------------------------------------
# Ejecucion de acciones
# ---------------------------------------------------------------------------
func _execute(actor: Battler, action: Dictionary) -> void:
	match action.get("type", "defend"):
		"attack":
			var tgt: Battler = action["target"]
			if not tgt.is_alive():
				tgt = _first_living(_opponents_of(actor))
			if tgt == null: return
			var r := DamageFormula.physical(actor, tgt)
			tgt.take_damage(r["amount"])
			_set_message("%s ataca a %s%s" % [actor.name, tgt.name,
				"  ¡CRITICO!" if r["crit"] else ""])
			await _hit_fx(tgt, r["amount"], false)
		"magic":
			var sp: SpellData = GameData.get_spell(action["spell"])
			actor.cur_mp = maxi(0, actor.cur_mp - sp.mp_cost)
			if sp.kind == "damage":
				var tgt: Battler = action["target"]
				if not tgt.is_alive():
					tgt = _first_living(_opponents_of(actor))
				if tgt == null: return
				var r := DamageFormula.magical(sp.power, actor, tgt, sp.element)
				tgt.take_damage(r["amount"])
				_set_message("%s lanza %s a %s%s" % [actor.name, sp.name, tgt.name,
					"  ¡Debilidad!" if r["crit"] else ""])
				await _hit_fx(tgt, r["amount"], false)
			else:  # heal
				if action.has("targets"):
					_set_message("%s lanza %s" % [actor.name, sp.name])
					for t in action["targets"]:
						var amt := DamageFormula.healing(sp.power, actor)
						t.heal(amt)
						await _hit_fx(t, amt, true)
				else:
					var t: Battler = action["target"]
					var amt := DamageFormula.healing(sp.power, actor)
					t.heal(amt)
					_set_message("%s lanza %s sobre %s" % [actor.name, sp.name, t.name])
					await _hit_fx(t, amt, true)
		"item":
			var it: ItemData = GameData.get_item(action["item"])
			GameState.consume_item(it.id)
			var t: Battler = action["target"]
			_apply_item(actor, it, t)
			await _wait(0.4)
		"defend":
			actor.defending = true
			_set_message("%s se defiende." % actor.name)
			await _wait(0.5)
		"flee":
			if DamageFormula.flee_success(actor.speed, _avg_enemy_speed()):
				_set_message("¡Escapaste!")
				await _wait(0.6)
				GameState.battle_result = "flee"
				_ended = true
				SceneManager.return_to_overworld()
			else:
				_set_message("¡No pudiste huir!")
				await _wait(0.6)
	_refresh_status()
	await _wait(0.25)


func _apply_item(_actor: Battler, item: ItemData, target: Battler) -> void:
	match item.effect:
		"heal_hp":
			target.heal(item.power)
			_set_message("%s recupera %d PV." % [target.name, item.power])
			_hit_fx(target, item.power, true)
		"heal_mp":
			target.restore_mp(item.power)
			_set_message("%s recupera %d PM." % [target.name, item.power])
		"damage":
			target.take_damage(item.power)
			_set_message("¡%s recibe %d de dano!" % [target.name, item.power])
			_hit_fx(target, item.power, false)
		"revive":
			target.cur_hp = int(target.max_hp / 2)
			_set_message("¡%s revive!" % target.name)


# ---------------------------------------------------------------------------
# Efectos visuales
# ---------------------------------------------------------------------------
func _hit_fx(target: Battler, amount: int, is_heal: bool) -> void:
	var spr: TextureRect = _sprite_of.get(target, null)
	if spr == null:
		return
	# numero flotante
	var lbl := Label.new()
	lbl.text = ("+%d" % amount) if is_heal else str(amount)
	lbl.add_theme_color_override("font_color",
		Color(0.4, 1.0, 0.5) if is_heal else Color(1.0, 0.9, 0.3))
	lbl.add_theme_font_size_override("font_size", 20)
	lbl.position = spr.position + Vector2(spr.size.x * spr.scale.x * 0.3, -8)
	_sprite_holder.add_child(lbl)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(lbl, "position:y", lbl.position.y - 28, 0.6)
	tw.tween_property(lbl, "modulate:a", 0.0, 0.6)
	# flash del sprite
	if not is_heal:
		var flash := create_tween()
		flash.tween_property(spr, "modulate", Color(1, 0.4, 0.4, 1), 0.05)
		flash.tween_property(spr, "modulate", Color(1, 1, 1, 1), 0.1)
	await _wait(0.35)
	if is_instance_valid(lbl):
		lbl.queue_free()


# ---------------------------------------------------------------------------
# Fin de combate
# ---------------------------------------------------------------------------
func _check_end() -> bool:
	if _living(_enemies).is_empty():
		_victory()
		return true
	if _living(_party).is_empty():
		_defeat()
		return true
	return false


func _victory() -> void:
	_ended = true
	var total_exp := 0
	var total_gold := 0
	for e in _enemies:
		total_exp += e.exp_reward
		total_gold += e.gold_reward
	GameState.gold += total_gold

	# sincroniza PV/PM al Hero y reparte experiencia a los vivos
	var levelups: Array[String] = []
	for b in _party:
		b.sync_to_hero()
	for h in GameState.party:
		if h.is_alive():
			var gained := h.gain_exp(total_exp)
			if gained > 0:
				levelups.append("%s sube a Lv%d" % [h.data.name, h.level])
		else:
			h.cur_hp = 1  # revive minimo tras la victoria
	if GameState.pending_is_boss and GameState.pending_boss_flag != "":
		GameState.set_flag(GameState.pending_boss_flag)
	GameState.battle_result = "win"

	var msg := "¡Victoria!  +%d EXP  +%d oro" % [total_exp, total_gold]
	if not levelups.is_empty():
		msg += "\n" + "\n".join(levelups)
	_end_screen(msg, Callable(SceneManager, "return_to_overworld"))


func _defeat() -> void:
	_ended = true
	GameState.battle_result = "lose"
	_end_screen("Tu grupo ha caido...", Callable(SceneManager, "goto_game_over"))


func _end_screen(text: String, cont: Callable) -> void:
	_cmd_panel.visible = false
	_set_message(text + "\n\n[ Enter para continuar ]")
	while true:
		await get_tree().process_frame
		if Input.is_action_just_pressed("interact") or Input.is_action_just_pressed("ui_accept"):
			break
	cont.call()


# ---------------------------------------------------------------------------
# Menus (foco de teclado + cancelar)
# ---------------------------------------------------------------------------
func _menu(labels: Array, allow_cancel: bool, disabled: Array = []) -> int:
	for c in _cmd_box.get_children():
		c.queue_free()
	_cmd_panel.visible = true
	var first: Button = null
	for i in labels.size():
		var b := Button.new()
		b.text = str(labels[i])
		b.focus_mode = Control.FOCUS_ALL
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		if i < disabled.size() and bool(disabled[i]):
			b.disabled = true
		else:
			var idx := i
			b.pressed.connect(func() -> void:
				if not _menu_active: return
				_menu_active = false
				_choice.emit(idx))
			if first == null:
				first = b
		_cmd_box.add_child(b)
	_menu_active = true
	_menu_allow_cancel = allow_cancel
	if first != null:
		first.grab_focus()
	var result: int = await _choice
	_cmd_panel.visible = false
	return result


func _input(event: InputEvent) -> void:
	if _menu_active and _menu_allow_cancel:
		if event.is_action_pressed("ui_cancel") or event.is_action_pressed("menu"):
			_menu_active = false
			_choice.emit(-1)
			get_viewport().set_input_as_handled()


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
func _living(list: Array[Battler]) -> Array[Battler]:
	var out: Array[Battler] = []
	for b in list:
		if b.is_alive():
			out.append(b)
	return out


func _dead(list: Array[Battler]) -> Array[Battler]:
	var out: Array[Battler] = []
	for b in list:
		if not b.is_alive():
			out.append(b)
	return out


func _first_living(list: Array[Battler]) -> Battler:
	for b in list:
		if b.is_alive():
			return b
	return null


func _opponents_of(actor: Battler) -> Array[Battler]:
	return _party if not actor.is_player else _enemies


func _avg_enemy_speed() -> int:
	var living := _living(_enemies)
	if living.is_empty():
		return 1
	var total := 0
	for e in living:
		total += e.speed
	return int(total / living.size())


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
