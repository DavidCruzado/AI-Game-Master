"""Tests for the fallback keyword parser."""

from game.keyword_parser import keyword_parse


def test_simple_move():
    assert keyword_parse("go north") == [{"action": "move", "target": "north"}]


def test_short_direction():
    assert keyword_parse("n") == [{"action": "move", "target": "n"}]


def test_compound_command():
    assert keyword_parse("pick up the lantern and head north") == [
        {"action": "take", "target": "lantern"},
        {"action": "move", "target": "north"},
    ]


def test_attack_and_use():
    assert keyword_parse("attack skeleton, drink potion") == [
        {"action": "attack", "target": "skeleton"},
        {"action": "use", "target": "potion"},
    ]


def test_unknown_and_empty():
    assert keyword_parse("dance wildly")[0]["action"] == "unknown"
    assert keyword_parse("")[0]["action"] == "unknown"
