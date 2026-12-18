"""Story data for The Lost Treasure: story text, rooms, items and enemies as plain data (no logic).

The engine, parser and narrator are generic. To make a different adventure, write a new version
of this file: the rules code does not change.
"""

import copy

# ---- Story: shown to the player and given to the narrator as its setting and tone ----
STORY_TITLE = "The Lost Treasure"
STORY_PREMISE = ("A dark-fantasy adventure. The player is a treasure hunter searching a rain-soaked "
                 "crypt for the Queen's lost treasure, a crown that many have sought and none "
                 "returned from. Tone: atmospheric and slightly ominous.")
STORY_EXPOSITION = ("*You are a treasure hunter, drawn to a rain-soaked crypt by the legend of the "
                    "Queen's lost treasure: a crown said to rest somewhere in the vault below. Many "
                    "have tried to claim it. None came back alive. Will you be the one to find it?*")
STORY_INTRO = ("You stand before the Queen's crypt, the last place the lost treasure was ever seen. "
               "Type what you want to do, in your own words.")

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
LIGHT_SOURCE = "lantern"  # item needed to see in dark rooms
UNARMED_DAMAGE = 1
WEAPON = "old sword"
WEAPON_DAMAGE = 3
POTION = "healing potion"
POTION_HEAL = 5


def new_world():
    """Return fresh, independent copies of the rooms and enemies for a new game."""
    return copy.deepcopy(ROOMS), copy.deepcopy(ENEMIES)
