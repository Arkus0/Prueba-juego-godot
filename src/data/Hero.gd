class_name Hero
extends RefCounted
## Instancia en juego de un personaje de la party (estado mutable).

var data: CharacterData
var level: int
var exp: int
var cur_hp: int
var cur_mp: int

static func create(char_data: CharacterData) -> Hero:
	var h := Hero.new()
	h.data = char_data
	h.level = char_data.start_level
	h.exp = 0
	h.cur_hp = h.max_hp()
	h.cur_mp = h.max_mp()
	return h

func max_hp() -> int: return data.stat_at("max_hp", level)
func max_mp() -> int: return data.stat_at("max_mp", level)
func strength() -> int: return data.stat_at("strength", level)
func defense() -> int: return data.stat_at("defense", level)
func magic() -> int: return data.stat_at("magic", level)
func mdef() -> int: return data.stat_at("mdef", level)
func speed() -> int: return data.stat_at("speed", level)

func known_spells() -> Array[String]:
	return data.spells_up_to(level)

func is_alive() -> bool: return cur_hp > 0

func clamp_vitals() -> void:
	cur_hp = clampi(cur_hp, 0, max_hp())
	cur_mp = clampi(cur_mp, 0, max_mp())

## Devuelve el exp necesario para pasar del nivel dado al siguiente.
func exp_to_next() -> int:
	var b: float = float(GameData.balance.get("exp_curve_base", 20.0))
	var p: float = float(GameData.balance.get("exp_curve_pow", 1.6))
	return int(round(b * pow(float(level), p)))

## Otorga experiencia y devuelve el numero de niveles subidos.
func gain_exp(amount: int) -> int:
	exp += amount
	var gained := 0
	while exp >= exp_to_next():
		exp -= exp_to_next()
		level += 1
		gained += 1
		var heal_ratio: float = float(GameData.balance.get("levelup_heal_ratio", 0.35))
		cur_hp = min(max_hp(), cur_hp + int(round(max_hp() * heal_ratio)))
		cur_mp = min(max_mp(), cur_mp + int(round(max_mp() * heal_ratio)))
	return gained
