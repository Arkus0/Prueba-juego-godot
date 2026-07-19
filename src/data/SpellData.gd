class_name SpellData
extends RefCounted
## Definicion de un hechizo, cargada desde data/spells.json.

var id: String
var name: String
var mp_cost: int
var power: int
var kind: String       ## "damage" | "heal"
var element: String
var target: String      ## "enemy" | "ally" | "all_enemies" | "all_allies"

static func from_dict(spell_id: String, d: Dictionary) -> SpellData:
	var s := SpellData.new()
	s.id = spell_id
	s.name = d.get("name", spell_id)
	s.mp_cost = int(d.get("mp_cost", 0))
	s.power = int(d.get("power", 0))
	s.kind = d.get("kind", "damage")
	s.element = d.get("element", "neutral")
	s.target = d.get("target", "enemy")
	return s
