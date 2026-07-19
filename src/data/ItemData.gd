class_name ItemData
extends RefCounted
## Definicion de un objeto consumible, cargada desde data/items.json.

var id: String
var name: String
var desc: String
var effect: String      ## "heal_hp" | "heal_mp" | "damage" | "revive"
var power: int
var target: String       ## "ally" | "enemy" | "ally_dead"

static func from_dict(item_id: String, d: Dictionary) -> ItemData:
	var it := ItemData.new()
	it.id = item_id
	it.name = d.get("name", item_id)
	it.desc = d.get("desc", "")
	it.effect = d.get("effect", "heal_hp")
	it.power = int(d.get("power", 0))
	it.target = d.get("target", "ally")
	return it
