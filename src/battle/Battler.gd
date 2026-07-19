class_name Battler
extends RefCounted
## Entidad de combate. Envuelve a un Hero (party) o a un EnemyData (enemigo).

var name: String
var is_player: bool
var sprite_path: String
var max_hp: int
var max_mp: int
var cur_hp: int
var cur_mp: int
var strength: int
var defense: int
var magic: int
var mdef: int
var speed: int
var spells: Array[String]
var weak: String = ""
var ai: String = "attack"
var exp_reward: int = 0
var gold_reward: int = 0

# Estado en combate
var atb: float = 0.0
var defending: bool = false

# Enlaces de retorno (solo party) para sincronizar tras la batalla
var hero: Hero = null

static func from_hero(h: Hero) -> Battler:
	var b := Battler.new()
	b.hero = h
	b.is_player = true
	b.name = h.data.name
	b.sprite_path = h.data.sprite_path
	b.max_hp = h.max_hp()
	b.max_mp = h.max_mp()
	b.cur_hp = h.cur_hp
	b.cur_mp = h.cur_mp
	b.strength = h.strength()
	b.defense = h.defense()
	b.magic = h.magic()
	b.mdef = h.mdef()
	b.speed = h.speed()
	b.spells = h.known_spells()
	return b

static func from_enemy(e: EnemyData) -> Battler:
	var b := Battler.new()
	b.is_player = false
	b.name = e.name
	b.sprite_path = e.sprite_path
	b.max_hp = e.max_hp
	b.max_mp = e.max_mp
	b.cur_hp = e.max_hp
	b.cur_mp = e.max_mp
	b.strength = e.strength
	b.defense = e.defense
	b.magic = e.magic
	b.mdef = e.mdef
	b.speed = e.speed
	b.spells = e.spells.duplicate()
	b.weak = e.weak
	b.ai = e.ai
	b.exp_reward = e.exp_reward
	b.gold_reward = e.gold_reward
	return b

func is_alive() -> bool: return cur_hp > 0

func take_damage(amount: int) -> void:
	cur_hp = clampi(cur_hp - amount, 0, max_hp)

func heal(amount: int) -> void:
	cur_hp = clampi(cur_hp + amount, 0, max_hp)

func restore_mp(amount: int) -> void:
	cur_mp = clampi(cur_mp + amount, 0, max_mp)

## Sincroniza el estado final al Hero de la party (PV/PM tras el combate).
func sync_to_hero() -> void:
	if hero != null:
		hero.cur_hp = cur_hp
		hero.cur_mp = cur_mp
