extends Node
## Autoload. Estado persistente de la partida: party, oro, inventario y flags.

const PARTY_IDS := ["kael", "lyra", "boro"]
const STARTING_INVENTORY := {"pocion": 5, "eter": 2, "bomba": 2, "fenix": 1}

var party: Array[Hero] = []
var gold: int = 0
var inventory: Dictionary = {}     ## item_id -> count
var flags: Dictionary = {}         ## flag -> bool

# Contexto de transicion overworld <-> batalla
var current_map: String = "town"
var pending_spawn: Vector2i = Vector2i.ZERO
var return_position: Vector2i = Vector2i.ZERO   ## celda del jugador antes de la batalla
var pending_encounter: Array = []               ## ids de enemigos para la proxima batalla
var pending_is_boss: bool = false
var pending_boss_flag: String = ""               ## flag a activar si se gana la batalla de jefe
var battle_result: String = ""                   ## "win" | "lose" | "flee"

func new_game() -> void:
	party.clear()
	for cid in PARTY_IDS:
		var cd: CharacterData = GameData.get_character(cid)
		if cd != null:
			party.append(Hero.create(cd))
	gold = 100
	inventory = STARTING_INVENTORY.duplicate(true)
	flags.clear()
	current_map = "town"
	pending_spawn = Vector2i.ZERO

func living_party() -> Array[Hero]:
	var out: Array[Hero] = []
	for h in party:
		if h.is_alive():
			out.append(h)
	return out

func party_wiped() -> bool:
	return living_party().is_empty()

# --- Inventario ---
func item_count(id: String) -> int:
	return int(inventory.get(id, 0))

func add_item(id: String, amount: int = 1) -> void:
	inventory[id] = item_count(id) + amount

func consume_item(id: String) -> bool:
	var n := item_count(id)
	if n <= 0:
		return false
	inventory[id] = n - 1
	if inventory[id] <= 0:
		inventory.erase(id)
	return true

func owned_items() -> Array[String]:
	var out: Array[String] = []
	for id in inventory:
		if item_count(id) > 0:
			out.append(id)
	return out

func set_flag(name: String, value: bool = true) -> void:
	flags[name] = value

func has_flag(name: String) -> bool:
	return bool(flags.get(name, false))
