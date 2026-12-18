"""Game engine: the rules and state of the adventure. Pure Python, no AI is used here."""

from dataclasses import dataclass, field

from game import world

VALID_ACTIONS = ("look", "move", "take", "use", "attack", "inventory", "help", "unknown")
MAX_ACTIONS_PER_TURN = 3
DIRECTION_ALIASES = {"n": "north", "s": "south", "e": "east", "w": "west",
                     "up": "north", "down": "south"}


@dataclass
class GameState:
    """Everything that is true about the current game. Only the engine changes it."""
    room: str = world.START_ROOM
    hp: int = world.PLAYER_MAX_HP
    max_hp: int = world.PLAYER_MAX_HP
    inventory: list = field(default_factory=list)
    rooms: dict = field(default_factory=dict)
    enemies: dict = field(default_factory=dict)
    turn: int = 0
    max_turns: int = world.MAX_TURNS
    status: str = "playing"  # "playing", "won" or "lost"
    visited: list = field(default_factory=lambda: [world.START_ROOM])  # rooms the player has seen
    journal: list = field(default_factory=list)  # short log of everything the player has done


def new_game():
    """Create a new GameState with a fresh copy of the world."""
    rooms, enemies = world.new_world()
    return GameState(rooms=rooms, enemies=enemies)


def fact(ok, text, action="", target=""):
    """Build one fact: a record of what really happened when an action was applied."""
    return {"ok": ok, "action": action, "target": target, "text": text}


def _match(name, candidates):
    """Find the candidate that best matches a loose name like 'key' -> 'rusty key'."""
    if not name:
        return None
    name = name.lower().strip()
    for c in candidates:
        if c == name:
            return c
    for c in candidates:
        if name in c or c in name:
            return c
    return None


def enemies_in_room(state):
    """Return the names of living enemies in the player's current room."""
    return [n for n, e in state.enemies.items() if e["room"] == state.room and e["hp"] > 0]


def visible_items(state):
    """Return items the player can see here (none in a dark room without a light source)."""
    room = state.rooms[state.room]
    if room["dark"] and world.LIGHT_SOURCE not in state.inventory:
        return []
    return list(room["items"])


def describe_room(state):
    """Return a plain-text description of the current room built from the real state."""
    room = state.rooms[state.room]
    parts = [f"{room['name']}: {room['description']}"]
    if room["dark"] and world.LIGHT_SOURCE not in state.inventory:
        parts.append("It is too dark to see anything here.")
    items = visible_items(state)
    if items:
        parts.append("You see: " + ", ".join(items) + ".")
    for enemy in enemies_in_room(state):
        parts.append(f"A {enemy} blocks your way ({state.enemies[enemy]['hp']} HP).")
    parts.append("Exits: " + ", ".join(room["exits"]) + ".")
    return " ".join(parts)


def do_look(state, target):
    """Describe the current room."""
    return fact(True, describe_room(state), "look")


def do_move(state, target):
    """Move the player through an exit, respecting locks and guards."""
    direction = DIRECTION_ALIASES.get((target or "").lower().strip(), (target or "").lower().strip())
    room = state.rooms[state.room]
    if direction not in room["exits"]:
        return fact(False, f"There is no way to go '{target}' from here.", "move", target)
    for enemy in enemies_in_room(state):
        if state.enemies[enemy].get("guards") == direction:
            return fact(False, f"The {enemy} blocks the way {direction}.", "move", direction)
    key = room["locked"].get(direction)
    unlocked_text = ""
    if key:
        if key not in state.inventory:
            return fact(False, f"The way {direction} is locked. You need the {key}.", "move", direction)
        del room["locked"][direction]
        unlocked_text = f"You unlock the way {direction} with the {key}. "
    state.room = room["exits"][direction]
    if state.room in state.visited:
        arrival = "You return to a place you have been before. "
    else:
        state.visited.append(state.room)
        arrival = "You enter this place for the first time. "
    return fact(True, unlocked_text + "You go " + direction + ". " + arrival + describe_room(state),
                "move", direction)


def do_take(state, target):
    """Pick up an item from the current room."""
    room = state.rooms[state.room]
    item = _match(target, visible_items(state))
    if not item:
        if room["dark"] and world.LIGHT_SOURCE not in state.inventory and _match(target, room["items"]):
            return fact(False, "It is too dark to find anything here.", "take", target)
        return fact(False, f"There is no '{target}' here to take.", "take", target)
    room["items"].remove(item)
    state.inventory.append(item)
    if item == world.GOAL_ITEM:
        state.status = "won"
        return fact(True, f"You take the {item}. You have won!", "take", item)
    return fact(True, f"You take the {item}.", "take", item)


def do_use(state, target):
    """Use an item from the inventory (potion heals; key unlocks a nearby door)."""
    item = _match(target, state.inventory)
    if not item:
        return fact(False, f"You don't have '{target}'.", "use", target)
    if item == world.POTION:
        healed = min(world.POTION_HEAL, state.max_hp - state.hp)
        state.hp += healed
        state.inventory.remove(item)
        return fact(True, f"You drink the {item} and recover {healed} HP ({state.hp}/{state.max_hp}).", "use", item)
    room = state.rooms[state.room]
    for direction, key in list(room["locked"].items()):
        if key == item:
            del room["locked"][direction]
            return fact(True, f"You unlock the way {direction} with the {item}.", "use", item)
    return fact(False, f"Nothing happens when you use the {item} here.", "use", item)


def do_attack(state, target):
    """Attack an enemy in the room; it strikes back if it survives."""
    enemies = enemies_in_room(state)
    enemy = _match(target, enemies) or (enemies[0] if enemies and not target else None)
    if not enemy:
        return fact(False, "There is nothing here to attack." if not enemies
                    else f"There is no '{target}' here.", "attack", target)
    damage = world.WEAPON_DAMAGE if world.WEAPON in state.inventory else world.UNARMED_DAMAGE
    foe = state.enemies[enemy]
    foe["hp"] = max(0, foe["hp"] - damage)
    text = f"You hit the {enemy} for {damage} damage ({foe['hp']} HP left)."
    if foe["hp"] == 0:
        return fact(True, text + f" The {enemy} collapses into dust.", "attack", enemy)
    state.hp = max(0, state.hp - foe["damage"])
    text += f" The {enemy} strikes back for {foe['damage']} damage ({state.hp}/{state.max_hp} HP)."
    if state.hp == 0:
        state.status = "lost"
        text += " You fall. Game over."
    return fact(True, text, "attack", enemy)


def do_inventory(state, target):
    """List what the player is carrying."""
    items = ", ".join(state.inventory) if state.inventory else "nothing"
    return fact(True, f"You are carrying: {items}. HP {state.hp}/{state.max_hp}.", "inventory")


def do_help(state, target):
    """Explain the commands the game understands."""
    return fact(True, "You can look, move <direction>, take <item>, use <item>, attack <enemy>, "
                      "and check your inventory.", "help")


HANDLERS = {"look": do_look, "move": do_move, "take": do_take, "use": do_use,
            "attack": do_attack, "inventory": do_inventory, "help": do_help}


def apply_action(state, action):
    """Apply one action dict like {'action': 'move', 'target': 'north'} and return a fact."""
    if state.status != "playing":
        return fact(False, "The game is over. Start a new game to play again.", "none")
    name = str(action.get("action", "unknown")).lower().strip()
    target = str(action.get("target", "") or "")
    handler = HANDLERS.get(name)
    if handler is None:
        return fact(False, "That is not something you can do here.", "unknown", target)
    return handler(state, target)


JOURNAL_LIMIT = 30  # how many recent journal entries are shown to the narrator


def journal_entry(turn, action, f):
    """Summarise one action and its result as a short journal line, e.g. 'Turn 3: take lantern (done)'."""
    name, target = action.get("action", "unknown"), str(action.get("target", "") or "")[:50]
    if f["action"] == "unknown" or name == "unknown":
        return f"Turn {turn}: {target or 'did something unusual'} (role-play, not a game action)"
    result = "done" if f["ok"] else "failed: " + f["text"][:60]
    return f"Turn {turn}: {name} {target}".rstrip() + f" ({result})"


def journal_text(state, limit=JOURNAL_LIMIT):
    """Return the most recent journal entries as text (the game's long-term memory)."""
    return "\n".join(state.journal[-limit:]) if state.journal else "(nothing yet)"


def play_turn(state, actions):
    """Apply up to MAX_ACTIONS_PER_TURN actions for one player turn and return the facts."""
    if state.status != "playing":
        return [apply_action(state, {"action": "look"})]
    state.turn += 1
    facts = []
    for action in (actions or [{"action": "unknown"}])[:MAX_ACTIONS_PER_TURN]:
        f = apply_action(state, action)
        facts.append(f)
        state.journal.append(journal_entry(state.turn, action, f))
        if state.status != "playing":
            break  # stop as soon as the game is won or lost
    if state.status == "playing" and state.turn >= state.max_turns:
        state.status = "lost"
        facts.append(fact(False, "The crypt floods. You ran out of time. Game over.", "none"))
    return facts


def status_panel(state):
    """Return a short text panel of the real game state for the UI."""
    room = state.rooms[state.room]["name"]
    items = ", ".join(state.inventory) if state.inventory else "(empty)"
    return (f"Room: {room}\nHP: {state.hp}/{state.max_hp}\nInventory: {items}\n"
            f"Explored: {len(state.visited)}/{len(state.rooms)} rooms\n"
            f"Turn: {state.turn}/{state.max_turns}\nStatus: {state.status}")
