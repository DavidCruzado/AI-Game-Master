"""AI Game Master: Gradio web UI that runs the turn loop (parse -> engine -> narrate)."""

import json
import os
import time

import gradio as gr

from game import ai_parser, engine, narrator

MAX_INPUT_CHARS = 300
LOG_FILE = os.path.join("logs", "turns.jsonl")
INTRO = ("You stand before the Queen's crypt, the last place the lost treasure was ever seen. "
         "Type what you want to do, in your own words.")
EXPOSITION = ("*You are a treasure hunter, drawn to a rain-soaked crypt by the legend of the Queen's "
              "lost treasure: a crown said to rest somewhere in the vault below. Many have tried to "
              "claim it. None came back alive. Will you be the one to find it?*")
HOW_TO_PLAY = """### How to play
Type in your own words. The Game Master understands things like:
- **Look around**: *"what's here?"*, *"look"*
- **Move**: *"go north"*, *"head east"*, *"run back south"*
- **Take items**: *"pick up the lantern"*, *"grab the key"*
- **Use items**: *"drink the potion"*, *"use the key"*
- **Fight**: *"attack the skeleton"*, *"swing my sword"*
- **Check your bag**: *"what am I carrying?"*

You can chain up to 3 actions: *"take the key and go west"*.
Stuck? Type **help**."""


def log_turn(record):
    """Append one turn's trace (input, actions, facts, providers) to a JSON Lines log."""
    try:
        os.makedirs("logs", exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
    except OSError:
        pass  # logging must never crash the game


def start_game():
    """Create a new game and return the initial UI values."""
    state = engine.new_game()
    opening = INTRO + "\n\n" + engine.describe_room(state)
    chat = [{"role": "assistant", "content": opening}]
    return state, [opening], chat, engine.status_panel(state), "", "", engine.journal_text(state)


def take_turn(player_text, state, history, chat):
    """Run one full turn and return updated state, history, chat, status panel and trace."""
    player_text = (player_text or "").strip()[:MAX_INPUT_CHARS]
    if not player_text:
        chat = chat + [{"role": "assistant", "content": "The crypt waits for you to act. (Type a command.)"}]
        return state, history, chat, engine.status_panel(state), "", "", engine.journal_text(state)

    try:
        actions, parser_source = ai_parser.parse(player_text, state)
        facts = engine.play_turn(state, actions)
        story, narrator_source = narrator.narrate(player_text, facts, state, history)
    except Exception as e:  # last line of defence: show a message instead of crashing
        story = f"Something went wrong this turn ({type(e).__name__}). Please try again."
        actions, facts, parser_source, narrator_source = [], [], "error", "error"

    if state.status == "won":
        story += "\n\n🏆 **You won!** Press *New game* to play again."
    elif state.status == "lost":
        story += "\n\n💀 **Game over.** Press *New game* to try again."

    history = history + [f"Player: {player_text}", f"GM: {story}"]
    chat = chat + [{"role": "user", "content": player_text}, {"role": "assistant", "content": story}]
    trace = {"turn": state.turn, "parser": parser_source, "actions": actions,
             "facts": [f["text"] for f in facts], "narrator": narrator_source}
    log_turn({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "input": player_text, **trace})
    return (state, history, chat, engine.status_panel(state), json.dumps(trace, indent=2), "",
            engine.journal_text(state))


def build_ui():
    """Lay out the Gradio interface and connect the events."""
    with gr.Blocks(title="AI Game Master") as demo:
        gr.Markdown("# 🗝️ AI Game Master\n## The Lost Treasure\n" + EXPOSITION)
        state = gr.State()
        history = gr.State([])
        with gr.Row():
            with gr.Column(scale=3):
                chat = gr.Chatbot(height=480, label="Story")
                box = gr.Textbox(placeholder="e.g. pick up the lantern and head north",
                                 label="What do you do?", max_length=MAX_INPUT_CHARS)
                with gr.Row():
                    send = gr.Button("Act", variant="primary")
                    reset = gr.Button("New game")
            with gr.Column(scale=1):
                status = gr.Textbox(label="Game state (from code, not AI)", lines=7, interactive=False)
                with gr.Accordion("Adventure journal (the game's memory)", open=False):
                    journal = gr.Textbox(lines=8, max_lines=12, interactive=False, show_label=False)
                with gr.Accordion("How to play", open=True):
                    gr.Markdown(HOW_TO_PLAY)
                with gr.Accordion("Last turn trace (parser -> engine -> narrator)", open=False):
                    trace = gr.Code(language="json", label="Trace")
        outputs = [state, history, chat, status, trace, box, journal]
        send.click(take_turn, [box, state, history, chat], outputs)
        box.submit(take_turn, [box, state, history, chat], outputs)
        reset.click(start_game, None, outputs)
        demo.load(start_game, None, outputs)
    return demo


if __name__ == "__main__":
    build_ui().launch(inbrowser=True)  # opens the game in the browser automatically
