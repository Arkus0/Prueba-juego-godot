class_name BattleAI
extends RefCounted
## IA sencilla para los enemigos. Devuelve una accion:
##   {"type": "attack"|"magic", "spell": String, "target": Battler}

static func choose(actor: Battler, players: Array[Battler]) -> Dictionary:
	var living: Array[Battler] = []
	for p in players:
		if p.is_alive():
			living.append(p)
	if living.is_empty():
		return {"type": "attack", "target": null}
	var target: Battler = living[randi() % living.size()]

	if actor.ai == "caster" and not actor.spells.is_empty():
		# lanza hechizo si tiene PM suficiente, con 55% de probabilidad
		if randf() < 0.55:
			var castable: Array[String] = []
			for sid in actor.spells:
				var sp: SpellData = GameData.get_spell(sid)
				if sp != null and sp.kind == "damage" and actor.cur_mp >= sp.mp_cost:
					castable.append(sid)
			if not castable.is_empty():
				var chosen: String = castable[randi() % castable.size()]
				return {"type": "magic", "spell": chosen, "target": target}

	return {"type": "attack", "target": target}
