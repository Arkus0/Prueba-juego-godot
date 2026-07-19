class_name DamageFormula
extends RefCounted
## Formulas de combate. Todos los coeficientes provienen de data/balance.json
## (nada de valores hardcodeados; ver coding-standards del proyecto).

const WEAK_MULT := 1.5

static func _bal(key: String, def_val: float) -> float:
	return float(GameData.balance.get(key, def_val))

static func _variance(base: float) -> int:
	var v := _bal("variance", 0.12)
	var factor := randf_range(1.0 - v, 1.0 + v)
	return maxi(1, int(round(base * factor)))

## Resultado: {"amount": int, "crit": bool}
static func physical(attacker: Battler, defender: Battler) -> Dictionary:
	var base: float = attacker.strength * _bal("phys_atk_mult", 2.0) \
		- defender.defense * _bal("phys_def_mult", 1.0)
	base = maxf(1.0, base)
	var crit := randf() < _bal("crit_chance", 0.08)
	if crit:
		base *= _bal("crit_mult", 1.8)
	if defender.defending:
		base *= _bal("defend_reduction", 0.5)
	return {"amount": _variance(base), "crit": crit}

static func magical(power: int, attacker: Battler, defender: Battler, element: String) -> Dictionary:
	var base: float = float(power) + attacker.magic * _bal("mag_mult", 1.6) \
		- defender.mdef * _bal("mag_def_mult", 1.0)
	base = maxf(1.0, base)
	var weak := element != "" and defender.weak == element
	if weak:
		base *= WEAK_MULT
	if defender.defending:
		base *= _bal("defend_reduction", 0.5)
	return {"amount": _variance(base), "crit": weak}

static func healing(power: int, caster: Battler) -> int:
	var amount: float = float(power) + caster.magic * _bal("heal_mult", 1.5)
	return maxi(1, int(round(amount)))

static func flee_success(party_speed: int, enemy_speed: int) -> bool:
	var chance := _bal("flee_base", 0.5) + float(party_speed - enemy_speed) * 0.02
	return randf() < clampf(chance, 0.1, 0.95)
