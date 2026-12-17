"""World data for The Lost Treasure: rooms, items and enemies as plain data (no logic)."""

import copy

START_ROOM = "entrance"
GOAL_ITEM = "queen's crown"
PLAYER_MAX_HP = 10
MAX_TURNS = 40

# Each room: name, description, items on the floor, exits {direction: room_id},
# locked exits {direction: key item}, and whether the room is dark (needs a lantern to search).
ROOMS = {
    "entrance": {
        "name": "Crypt Entrance",
        "description": "Rain hisses on worn stones. A rusted iron gate blocks the way north; "
                       "an overgrown path leads east.",
        "items": ["lantern"],
        "exits": {"north": "hall", "east": "garden"},
        "locked": {"north": "rusty key"},
        "dark": False,
    },
    "garden": {
        "name": "Moonlit Garden",
        "description": "Weeds choke a ring of broken statues. One statue still holds out its stone hand.",
        "items": ["rusty key"],
        "exits": {"west": "entrance"},
        "locked": {},
        "dark": False,
    },
    "hall": {
        "name": "Hall of Bones",
        "description": "Bones line the walls in neat rows. A heavy door stands to the north; "
                       "a library lies east, the gate back south.",
        "items": [],
        "exits": {"south": "entrance", "north": "vault", "east": "library"},
        "locked": {},
        "dark": False,
    },
    "library": {
        "name": "Drowned Library",
        "description": "Shelves sag under swollen books. It is pitch black without a light.",
        "items": ["old sword", "healing potion"],
        "exits": {"west": "hall"},
        "locked": {},
        "dark": True,
    },
    "vault": {
        "name": "Queen's Vault",
        "description": "Gold dust glitters on every surface. On a stone plinth rests the Queen's crown, "
                       "the lost treasure itself.",
        "items": ["queen's crown"],
        "exits": {"south": "hall"},
        "locked": {},
        "dark": False,
    },
}

# Enemies: where they are, their HP and damage, and which exit they guard.
ENEMIES = {
    "skeleton guard": {"room": "hall", "hp": 6, "damage": 2, "guards": "north"},
}

# Damage the player deals: bare hands vs. with a weapon.
UNARMED_DAMAGE = 1
WEAPON = "old sword"
WEAPON_DAMAGE = 3
POTION = "healing potion"
POTION_HEAL = 5


def new_world():
    """Return fresh, independent copies of the rooms and enemies for a new game."""
    return copy.deepcopy(ROOMS), copy.deepcopy(ENEMIES)
