class_name UITheme
extends RefCounted
## Construye el Theme de ventanas azules estilo JRPG 16-bit (sin .tres externo).

const BG := Color(0.05, 0.08, 0.30)
const BG_DARK := Color(0.03, 0.05, 0.18)
const BORDER := Color(0.65, 0.80, 1.0)
const BORDER_DIM := Color(0.30, 0.45, 0.75)
const TEXT := Color(0.96, 0.97, 1.0)
const TEXT_DIM := Color(0.60, 0.66, 0.80)
const HILITE := Color(0.18, 0.30, 0.62)

static func window_style(dark: bool = false) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = BG_DARK if dark else BG
	s.border_color = BORDER
	s.set_border_width_all(2)
	s.set_corner_radius_all(4)
	s.set_content_margin_all(8)
	return s

static func _button_style(bg: Color, border: Color) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(1)
	s.set_corner_radius_all(3)
	s.content_margin_left = 8
	s.content_margin_right = 8
	s.content_margin_top = 3
	s.content_margin_bottom = 3
	return s

static func build() -> Theme:
	var t := Theme.new()
	t.default_font_size = 15

	# Panel / PanelContainer -> ventana azul
	for type_name in ["Panel", "PanelContainer"]:
		t.set_stylebox("panel", type_name, window_style())

	# Button -> item de menu con cursor de foco
	var transparent := StyleBoxFlat.new()
	transparent.bg_color = Color(0, 0, 0, 0)
	transparent.set_content_margin_all(4)
	t.set_stylebox("normal", "Button", transparent)
	t.set_stylebox("hover", "Button", _button_style(HILITE, Color(0, 0, 0, 0)))
	t.set_stylebox("pressed", "Button", _button_style(HILITE.darkened(0.1), BORDER))
	t.set_stylebox("focus", "Button", _button_style(HILITE, BORDER))
	t.set_stylebox("disabled", "Button", transparent)
	t.set_color("font_color", "Button", TEXT)
	t.set_color("font_hover_color", "Button", Color.WHITE)
	t.set_color("font_focus_color", "Button", Color.WHITE)
	t.set_color("font_pressed_color", "Button", Color.WHITE)
	t.set_color("font_disabled_color", "Button", TEXT_DIM)
	t.set_font_size("font_size", "Button", 15)

	# Label
	t.set_color("font_color", "Label", TEXT)

	# ProgressBar (HP/MP/ATB) fondo generico
	var pbg := StyleBoxFlat.new()
	pbg.bg_color = BG_DARK
	pbg.set_corner_radius_all(2)
	var pfg := StyleBoxFlat.new()
	pfg.bg_color = Color(0.4, 0.8, 0.4)
	pfg.set_corner_radius_all(2)
	t.set_stylebox("background", "ProgressBar", pbg)
	t.set_stylebox("fill", "ProgressBar", pfg)
	t.set_color("font_color", "ProgressBar", Color(0, 0, 0, 0))

	return t
