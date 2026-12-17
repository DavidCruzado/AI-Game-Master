"""Simple rule-based parser used when the AI parser is unavailable (no AI needed)."""

import re

VERBS = {
    "look": ["look", "l", "examine", "search", "where"],
    "move": ["go", "move", "walk", "run", "head", "enter", "north", "south", "east", "west",
             "n", "s", "e", "w"],
    "take": ["take", "get", "grab", "pick", "collect"],
    "use": ["use", "drink", "unlock", "open"],
    "attack": ["attack", "hit", "fight", "strike", "kill", "slash"],
    "inventory": ["inventory", "inv", "i", "items", "bag"],
    "help": ["help", "?", "commands"],
}
DIRECTIONS = {"north", "south", "east", "west", "n", "s", "e", "w"}
FILLER = {"the", "a", "an", "up", "to", "at", "with", "my", "go", "move", "walk", "head", "pick"}


def parse_clause(clause):
    """Turn one short clause like 'take the key' into an action dict."""
    words = re.findall(r"[a-z?]+", clause.lower())
    if not words:
        return None
    for action, verbs in VERBS.items():
        if words[0] in verbs:
            if action == "move":
                direction = next((w for w in words if w in DIRECTIONS), "")
                return {"action": "move", "target": direction}
            target = " ".join(w for w in words[1:] if w not in FILLER)
            return {"action": action, "target": target}
    return {"action": "unknown", "target": clause.strip()}


def keyword_parse(text):
    """Split player text on 'and', 'then', commas and full stops, and parse each part."""
    clauses = re.split(r"\band\b|\bthen\b|[,.;]", text or "")
    actions = [a for a in (parse_clause(c) for c in clauses) if a]
    return actions or [{"action": "unknown", "target": ""}]
