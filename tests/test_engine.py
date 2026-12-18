"""Tests for the game rules. These need no API key and no AI."""

from game.engine import new_game, play_turn, apply_action


def act(state, action, target=""):
    """Helper: apply one action and return the fact."""
    return apply_action(state, {"action": action, "target": target})


def test_new_game_starts_at_entrance_with_full_hp():
    s = new_game()
    assert s.room == "entrance" and s.hp == 10 and s.inventory == [] and s.status == "playing"


def test_take_item_moves_it_to_inventory():
    s = new_game()
    assert act(s, "take", "lantern")["ok"]
    assert "lantern" in s.inventory
    assert "lantern" not in s.rooms["entrance"]["items"]


def test_cannot_take_item_that_is_not_here():
    s = new_game()
    assert not act(s, "take", "crown")["ok"]
    assert s.inventory == []


def test_locked_gate_blocks_without_key():
    s = new_game()
    f = act(s, "move", "north")
    assert not f["ok"] and "locked" in f["text"]
    assert s.room == "entrance"


def test_key_unlocks_gate():
    s = new_game()
    act(s, "move", "east")
    act(s, "take", "key")  # loose name matches "rusty key"
    act(s, "move", "west")
    assert act(s, "move", "n")["ok"]
    assert s.room == "hall"


def test_invalid_direction_and_teleport_are_refused():
    s = new_game()
    assert not act(s, "move", "vault")["ok"]
    assert not act(s, "move", "up the chimney")["ok"]
    assert s.room == "entrance"


def test_unknown_action_is_refused():
    s = new_game()
    assert not act(s, "give_gold", "999")["ok"]


def test_dark_library_hides_items_without_lantern():
    s = new_game()
    s.inventory.append("rusty key")
    act(s, "move", "north")
    act(s, "move", "east")
    assert not act(s, "take", "sword")["ok"]
    s.inventory.append("lantern")
    assert act(s, "take", "sword")["ok"]


def test_guard_blocks_vault_until_defeated():
    s = new_game()
    s.inventory += ["rusty key", "old sword"]
    act(s, "move", "north")
    assert not act(s, "move", "north")["ok"]
    act(s, "attack", "skeleton")
    act(s, "attack", "skeleton")
    assert s.enemies["skeleton guard"]["hp"] == 0
    assert act(s, "move", "north")["ok"] and s.room == "vault"


def test_enemy_strikes_back_and_player_can_lose():
    s = new_game()
    s.inventory.append("rusty key")
    act(s, "move", "north")
    for _ in range(5):
        act(s, "attack", "skeleton")
    assert s.status == "lost" and s.hp == 0


def test_potion_heals_but_not_above_max():
    s = new_game()
    s.hp = 3
    s.inventory.append("healing potion")
    act(s, "use", "potion")
    assert s.hp == 8 and "healing potion" not in s.inventory
    s.inventory.append("healing potion")
    act(s, "use", "potion")
    assert s.hp == 10


def test_taking_crown_wins():
    s = new_game()
    s.room = "vault"
    assert act(s, "take", "crown")["ok"]
    assert s.status == "won"


def test_play_turn_continues_after_a_failed_action():
    s = new_game()
    facts = play_turn(s, [{"action": "move", "target": "south"},
                          {"action": "take", "target": "lantern"}])
    assert len(facts) == 2 and not facts[0]["ok"] and facts[1]["ok"]
    assert "lantern" in s.inventory  # the failed move did not cancel the take


def test_play_turn_limits_to_three_actions():
    s = new_game()
    facts = play_turn(s, [{"action": "look"}] * 5)
    assert len(facts) == 3 and s.turn == 1


def test_play_turn_stops_when_game_is_won():
    s = new_game()
    s.room = "vault"
    facts = play_turn(s, [{"action": "take", "target": "crown"}, {"action": "look"}])
    assert len(facts) == 1 and s.status == "won"


def test_turn_limit_ends_game():
    s = new_game()
    s.max_turns = 2
    play_turn(s, [{"action": "look"}])
    play_turn(s, [{"action": "look"}])
    assert s.status == "lost"


def test_no_actions_after_game_over():
    s = new_game()
    s.status = "won"
    assert not act(s, "take", "lantern")["ok"]


def test_full_winning_playthrough():
    s = new_game()
    script = [("take", "lantern"), ("move", "east"), ("take", "rusty key"), ("move", "west"),
              ("move", "north"), ("move", "east"), ("take", "sword"), ("take", "potion"),
              ("move", "west"), ("attack", "skeleton guard"), ("attack", ""), ("move", "north"),
              ("take", "crown")]
    for a, t in script:
        play_turn(s, [{"action": a, "target": t}])
    assert s.status == "won"


def test_game_remembers_visited_rooms():
    s = new_game()
    assert s.visited == ["entrance"]
    first = act(s, "move", "east")
    assert "first time" in first["text"] and s.visited == ["entrance", "garden"]
    back = act(s, "move", "west")
    assert "return" in back["text"] and s.visited == ["entrance", "garden"]


def test_journal_records_actions_and_role_play():
    s = new_game()
    play_turn(s, [{"action": "unknown", "target": "danced in the rain"},
                  {"action": "take", "target": "lantern"},
                  {"action": "move", "target": "north"}])
    assert len(s.journal) == 3
    assert "danced in the rain" in s.journal[0] and "role-play" in s.journal[0]
    assert "take lantern (done)" in s.journal[1]
    assert "failed" in s.journal[2]
