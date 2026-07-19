class_name EnemyData
extends RefCounted
## Definicion de un enemigo, cargada desde data/enemies.json.

var id: String
var name: String
var sprite_path: String
var max_hp: int
var max_mp: int
var strength: int
var defense: int
var magic: int
var mdef: int
var speed: int
var exp_reward: int
var gold_reward: int
var ai: String            ## "attack" | "caster"
var spells: Array[String]
var weak: String

static func from_dict(enemy_id: String, d: Dictionary) -> EnemyData:
	var e := EnemyData.new()
	e.id = enemy_id
	e.name = d.get("name", enemy_id)
	e.sprite_path = d.get("sprite", "")
	e.max_hp = int(d.get("max_hp", 1))
	e.max_mp = int(d.get("max_mp", 0))
	e.strength = int(d.get("strength", 1))
	e.defense = int(d.get("defense", 0))
	e.magic = int(d.get("magic", 0))
	e.mdef = int(d.get("mdef", 0))
	e.speed = int(d.get("speed", 1))
	e.exp_reward = int(d.get("exp", 0))
	e.gold_reward = int(d.get("gold", 0))
	e.ai = d.get("ai", "attack")
	e.weak = d.get("weak", "")
	e.spells = []
	for s in d.get("spells", []):
		e.spells.append(str(s))
	return e
