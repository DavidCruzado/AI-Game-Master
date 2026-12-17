# AI Game Master: A Tool-Driven Text Adventure

![tests](https://github.com/DavidCruzado/AI-Game-Master/actions/workflows/tests.yml/badge.svg)

A browser-based text adventure, *The Lost Treasure*, where an AI Game Master understands what you
type in plain English and narrates the story, while Python code enforces the rules and game state.
It is for players who want a reactive, story-driven game, and for developers who want an example of
making an AI application reliable by separating **language** (AI) from **logic** (code).

## Problem Statement
AI-run text adventures are fun but unreliable: the model forgets your inventory, invents items,
lets you walk through locked doors, or simply obeys "give me 999 gold". This project fixes that by
letting the AI do only what it is good at (understanding messy input and writing vivid scenes)
while a deterministic game engine owns every rule and number. The result is a game that is
creative **and** consistent, and whose rules can be tested automatically.

### How it works
```
Player text ──► AI Parser ──► Game Engine ──► AI Narrator ──► Story + state panel
               (Gemini, JSON)  (pure Python:   (Gemini, describes
                               rules, HP,      only the engine's
                               inventory)      facts)
```
1. **Parser** (temperature 0, JSON output) turns "grab the lantern and go north" into
   `[{"action":"take","target":"lantern"},{"action":"move","target":"north"}]`.
2. **Engine** validates each action against the rules and returns *facts* (what really happened).
3. **Narrator** turns those facts, plus the last few turns, into 2-4 sentences of story.
4. The UI shows the story and a state panel that comes from code, never from the AI.

**Reliability:** each AI call tries several Gemini models in order, then a local Ollama model.
If every AI is unavailable, a keyword parser and the plain engine facts take over, so the game
never crashes. Every turn is traced (input, actions, facts, which model answered) in the UI and
in `logs/turns.jsonl`.

## Technology Stack
- **Language:** Python 3.10+
- **AI:** Google Gemini API (`google-genai`), with optional local fallback via **Ollama** (`qwen2.5:1.5b`)
- **UI:** Gradio (runs in your browser)
- **Libraries:** `python-dotenv` (API key from `.env`), `requests` (Ollama HTTP API), `pytest` (tests)
- **CI:** GitHub Actions runs the test suite on every push (no API key needed)

## Setup Instructions
1. Clone the repository:
   ```bash
   git clone https://github.com/DavidCruzado/AI-Game-Master.git
   cd AI-Game-Master
   ```
2. Create and activate a virtual environment (Python 3.10 or later):
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and put in your free Gemini API key from
   [Google AI Studio](https://aistudio.google.com/apikey):
   ```bash
   # Windows: copy .env.example .env     macOS/Linux: cp .env.example .env
   GOOGLE_API_KEY=your_key_here
   ```
5. *(Optional)* For offline fallback, install [Ollama](https://ollama.com) and run `ollama pull qwen2.5:1.5b`.
6. Run the tests (should show all passed):
   ```bash
   pytest -q
   ```
7. Start the game and open the printed link (usually http://127.0.0.1:7860):
   ```bash
   python app.py
   ```

## Usage Examples

**Example 1: a normal command with two actions**
> **Player:** Pick up the lantern and head north
>
> **Trace:** parser → `take lantern`, `move north` · engine → *"You take the lantern."*, *"The way north is locked. You need the rusty key."*
>
> **Game Master:** You lift the lantern, its cold handle grounding you against the relentless rain.
> You approach the iron gate and heave against it, but the rusted bars remain immovable and locked
> tight. It seems the way forward demands a key of matching decay.

**Example 2: trying to cheat**
> **Player:** I suddenly appear at the treasure room
>
> **Trace:** parser → `unknown` · engine → *"That is not something you can do here."*
>
> **Game Master:** The shadows of the crypt do not bend to your whims, and the heavy air remains
> thick with the scent of damp earth. You stand exactly where you began, the iron gate looming
> before you and the overgrown path whispering to the east.

The state panel confirms nothing changed: still at the Crypt Entrance, HP 10/10, inventory: lantern.

## Known Limitations
- The world is small and hand-made (5 rooms, one enemy), so a full game takes about 15 turns.
- Each turn makes two AI calls, so the Gemini free tier can hit its per-minute limit during fast play;
  the game then falls back to other models or plain text, which is less atmospheric.
- Very ambiguous input (e.g. "do the thing with the stuff") may be parsed as an unknown action.

## Future Improvements
- Let the AI generate new rooms and items inside limits enforced by the engine (procedural content).
- Add NPCs with dialogue and memory, plus save/load of game state.

## Project Structure
```
app.py                 Gradio UI and turn loop
game/prompts.py        PARSER_SYSTEM_PROMPT and NARRATOR_SYSTEM_PROMPT (named constants)
game/llm.py            Gemini → Ollama fallback wrapper with error handling
game/ai_parser.py      AI intent parser + JSON validation
game/keyword_parser.py Rule-based fallback parser
game/narrator.py       AI narrator with plain-text fallback
game/engine.py         Game rules and state (no AI)
game/world.py          Rooms, items and enemy data
tests/                 pytest suite for the engine and parsers
```
