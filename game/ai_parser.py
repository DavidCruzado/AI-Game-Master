"""AI intent parser: turns free text into validated actions, with a keyword fallback."""

import json

from game import engine, llm
from game.keyword_parser import keyword_parse
from game.prompts import PARSER_SYSTEM_PROMPT


def build_context(state):
    """Describe what the player can currently interact with, for the parser."""
    room = state.rooms[state.room]
    return json.dumps({
        "room": room["name"],
        "exits": list(room["exits"]),
        "visible_items": engine.visible_items(state),
        "enemies": engine.enemies_in_room(state),
        "inventory": state.inventory,
    })


def validate_actions(data):
    """Keep only well-formed actions from the AI's JSON; return None if nothing is usable."""
    if isinstance(data, dict):
        data = data.get("actions", [])
    if not isinstance(data, list):
        return None
    actions = []
    for item in data[:engine.MAX_ACTIONS_PER_TURN]:
        if not isinstance(item, dict):
            continue
        name = str(item.get("action", "")).lower().strip()
        if name in engine.VALID_ACTIONS:
            actions.append({"action": name, "target": str(item.get("target", "") or "")})
    return actions or None


def parse(text, state):
    """Return (actions, source). Uses the AI first; falls back to the keyword parser."""
    recent = engine.journal_text(state, limit=3)  # lets the parser resolve "go back", "the gloom", etc.
    prompt = f"CONTEXT: {build_context(state)}\nRECENT ACTIONS:\n{recent}\nPLAYER: {text}"
    try:
        raw, provider = llm.generate(PARSER_SYSTEM_PROMPT, prompt, temperature=0.0, json_mode=True)
        actions = validate_actions(json.loads(raw))
        if actions:
            return actions, provider
    except (llm.LLMError, json.JSONDecodeError):
        pass
    return keyword_parse(text), "keyword-fallback"
