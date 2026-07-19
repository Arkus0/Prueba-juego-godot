extends Control
## Pantalla de titulo.

func _ready() -> void:
	theme = UITheme.build()
	set_anchors_preset(Control.PRESET_FULL_RECT)

	var bg := ColorRect.new()
	bg.color = Color(0.03, 0.04, 0.12)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)

	# Fondo pintado (320x180 escalado x2, pixel-perfect)
	var bg_art := TextureRect.new()
	bg_art.texture = load("res://assets/art/backgrounds/title.png")
	bg_art.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	bg_art.stretch_mode = TextureRect.STRETCH_SCALE
	bg_art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg_art.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg_art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg_art)

	var vb := VBoxContainer.new()
	vb.set_anchors_preset(Control.PRESET_CENTER)
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 10)
	vb.position = Vector2(-140, -90)
	vb.custom_minimum_size = Vector2(280, 0)
	add_child(vb)

	var title := Label.new()
	title.text = "CRISTALES DE AETHER"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 30)
	title.add_theme_color_override("font_color", UITheme.BORDER)
	vb.add_child(title)

	var sub := Label.new()
	sub.text = "Un JRPG de combate ATB\n"
	sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sub.add_theme_color_override("font_color", UITheme.TEXT_DIM)
	vb.add_child(sub)

	var panel := PanelContainer.new()
	vb.add_child(panel)
	var menu := VBoxContainer.new()
	menu.add_theme_constant_override("separation", 2)
	panel.add_child(menu)

	var new_btn := Button.new()
	new_btn.text = "Nuevo Juego"
	new_btn.focus_mode = Control.FOCUS_ALL
	new_btn.pressed.connect(_on_new_game)
	menu.add_child(new_btn)

	var quit_btn := Button.new()
	quit_btn.text = "Salir"
	quit_btn.focus_mode = Control.FOCUS_ALL
	quit_btn.pressed.connect(func() -> void: get_tree().quit())
	menu.add_child(quit_btn)

	new_btn.grab_focus()


func _on_new_game() -> void:
	GameState.new_game()
	SceneManager.goto_map("town", Vector2i.ZERO)
