extends Control
## Pantalla de Game Over.

func _ready() -> void:
	theme = UITheme.build()
	set_anchors_preset(Control.PRESET_FULL_RECT)

	var bg := ColorRect.new()
	bg.color = Color(0.02, 0.02, 0.05)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)

	var vb := VBoxContainer.new()
	vb.set_anchors_preset(Control.PRESET_CENTER)
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 12)
	vb.position = Vector2(-120, -50)
	vb.custom_minimum_size = Vector2(240, 0)
	add_child(vb)

	var label := Label.new()
	label.text = "GAME OVER"
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size", 34)
	label.add_theme_color_override("font_color", Color(0.85, 0.3, 0.3))
	vb.add_child(label)

	var btn := Button.new()
	btn.text = "Volver al titulo"
	btn.focus_mode = Control.FOCUS_ALL
	btn.pressed.connect(func() -> void: SceneManager.goto_title())
	vb.add_child(btn)
	btn.grab_focus()
