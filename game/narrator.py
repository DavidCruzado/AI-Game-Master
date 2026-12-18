"""AI narrator: turns engine facts into story text, falling back to plain facts if AI fails."""

import json

from game import engine, llm, world
from game.prompts import NARRATOR_SYSTEM_PROMPT

HISTORY_TURNS = 4  # how many recent turns of narration the narrator sees (context window)


def plain_text(facts):
    """Join the engine's fact texts into a readable message (used when AI is unavailable)."""
    return " ".join(f["text"] for f in facts)


def narrate(player_text, facts, state, history):
    """Return (narration, source) for this turn's facts."""
    prompt = (
        f"JOURNAL (everything the player has done so far):\n{engine.journal_text(state)}\n"
        f"RECENT STORY: {json.dumps(history[-HISTORY_TURNS:])}\n"
        f"PLAYER SAID: {player_text}\n"
        f"FACTS: {json.dumps(facts)}\n"
        f"CURRENT STATE: {engine.status_panel(state)}"
    )
    try:
        system = f"{NARRATOR_SYSTEM_PROMPT}\nSTORY: {world.STORY_TITLE}. {world.STORY_PREMISE}"
        text, provider = llm.generate(system, prompt, temperature=0.8)
        return text, provider
    except llm.LLMError:
        return plain_text(facts), "plain-facts-fallback"
