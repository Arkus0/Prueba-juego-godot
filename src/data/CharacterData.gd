class_name CharacterData
extends RefCounted
## Definicion base de un personaje jugable, desde data/characters.json.

var id: String
var name: String
var role: String
var sprite_path: String
var start_level: int
var base: Dictionary       ## nombre_stat -> valor base (int)
var growth: Dictionary     ## nombre_stat -> incremento por nivel (int)
var learnset: Array        ## [{level:int, spell:String}, ...]

static func from_dict(char_id: String, d: Dictionary) -> CharacterData:
	var c := CharacterData.new()
	c.id = char_id
	c.name = d.get("name", char_id)
	c.role = d.get("role", "")
	c.sprite_path = d.get("sprite", "")
	c.start_level = int(d.get("start_level", 1))
	c.base = d.get("base", {})
	c.growth = d.get("growth", {})
	c.learnset = d.get("learnset", [])
	return c

## Calcula el valor de un stat para un nivel dado.
func stat_at(stat_name: String, level: int) -> int:
	var b: float = float(base.get(stat_name, 0))
	var g: float = float(growth.get(stat_name, 0))
	return int(round(b + g * float(level - 1)))

## Devuelve los ids de hechizos aprendidos hasta cierto nivel.
func spells_up_to(level: int) -> Array[String]:
	var out: Array[String] = []
	for entry in learnset:
		if int(entry.get("level", 1)) <= level:
			out.append(str(entry.get("spell", "")))
	return out
