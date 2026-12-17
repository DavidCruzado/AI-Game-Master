"""Tests for validating the AI parser's JSON (no API calls are made)."""

from game.ai_parser import validate_actions


def test_accepts_valid_actions_dict():
    data = {"actions": [{"action": "take", "target": "lantern"}, {"action": "move", "target": "north"}]}
    assert validate_actions(data) == data["actions"]


def test_drops_invented_actions():
    data = {"actions": [{"action": "teleport", "target": "vault"}, {"action": "look", "target": ""}]}
    assert validate_actions(data) == [{"action": "look", "target": ""}]


def test_limits_to_three_actions():
    data = [{"action": "look", "target": ""}] * 5
    assert len(validate_actions(data)) == 3


def test_rejects_garbage():
    assert validate_actions("not a list") is None
    assert validate_actions({"actions": [{"action": "fly"}]}) is None
    assert validate_actions({"actions": ["look"]}) is None
