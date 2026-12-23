# Facilitator guide: tiny-gguf-lab workshop

A hands-on session of 2 hours 50 minutes for web developers new to machine learning. Attendees train a 1.9-million-parameter model on facts they choose, export it to GGUF, serve it locally and call it with the OpenAI and Anthropic SDKs. Why the workshop exists and what attendees leave able to do: [MISSION.md](MISSION.md). Sources: [RESOURCES.md](RESOURCES.md).

Each lesson is one HTML page in `lessons/`, built to be read on the attendee's own screen: a short explanation, a “Try it” list, two quiz questions with instant feedback, and one thing to read next. [reference/commands.html](reference/commands.html) and [reference/glossary.html](reference/glossary.html) print on one or two pages each. Hand them out.

## Before the day

Send this to attendees at least two days ahead. The Python environment is about 850 MB installed, most of it PyTorch, which is too much for venue Wi-Fi.

```
brew install uv llama.cpp httpie
git clone https://github.com/Oluwasetemi/tiny-gguf-lab
cd tiny-gguf-lab
uv sync
llama-server --version
git clone --depth 1 --branch b12977 https://github.com/ggml-org/llama.cpp ../llama.cpp
```

Ask them to reply with the build number `llama-server --version` prints. The last line clones llama.cpp's source, which lesson 4 uses to export and inspect GGUF files, so that lesson needs no network. Anyone whose build is not 12977 replaces `b12977` with `b` and their own build number before running it.

Also needed: Node 20 or later for `client.mjs`.

Not on a Mac? `uv`, `httpie` and Node install the usual way. For llama.cpp, point them to the prebuilt binaries on the [llama.cpp releases page](https://github.com/ggml-org/llama.cpp/releases). This path was not tested for the workshop.

Facilitator checklist:

- [ ] Run every “Try it” step yourself on the machine you will present from, the day before.
- [ ] Have the llama.cpp source cloned locally (`../llama.cpp`) so you can share it on a USB drive if GitHub is slow.
- [ ] Print `reference/commands.html` and `reference/glossary.html`.
- [ ] Start the deck (`cd slides && pnpm dev`, see [Slides](#slides)) and open it on the projector; the lessons open from its table of contents.

## Run of show

| Time | Lesson | What attendees do | Facilitator notes |
| --- | --- | --- | --- |
| 0:00–0:10 | Welcome | Confirm `uv sync`, `llama-server --version` and `ls ../llama.cpp/gguf-py` work | Pair anyone whose setup failed with a neighbour. Fix installs during lesson 1 rather than holding the room. |
| 0:10–0:30 | [1. What a language model does](lessons/0001-what-a-language-model-does.html) | Tokenize their own sentences | Live demo: tokenize “What is Docker?” and show it shatter into fragments. That image carries through to lesson 7. |
| 0:30–0:55 | [2. Train TinyTutor](lessons/0002-train-tinytutor.html) | `STEPS=50 uv run train.py`, then the full run | While the full run trains (about 43 s on an M-series Mac), read the train and validation loss curves together. Step-0 loss matching ln(700) is the moment it clicks. |
| 0:55–1:25 | [3. Teach it your own facts](lessons/0003-teach-it-your-own-facts.html) | Write 5–10 facts, edit `CHAT`, retrain | The longest hands-on block. Walk the room. Most mistakes are topic names that do not read well after “What is”. |
| 1:25–1:35 | Break | | |
| 1:35–2:00 | [4. GGUF and quantization](lessons/0004-gguf-and-quantization.html) | Export, run `gguf_dump.py`, play with the demo | Ask the room to predict the worst block before switching to Q4_0. |
| 2:00–2:15 | [5. Serve it locally](lessons/0005-serve-it-locally.html) | Start llama-server, check `/health`, chat in the browser | Expect a few port clashes; see below. |
| 2:15–2:35 | [6. Call it from code](lessons/0006-call-it-from-code.html) | HTTPie requests, `test_api.py`, `client.mjs` | Point out the base-URL difference between the two SDKs before they hit a 404. |
| 2:35–2:50 | [7. Memorizing is not understanding](lessons/0007-memorizing-vs-understanding.html) | Find and share their best failure | Collect three or four failures from the room and explain each with one earlier idea. It works as the closing discussion. |

For a 2-hour version, skip the hands-on parts of lesson 3 and lesson 4. Demo the export from your machine and have everyone use the included model.

## What actually happens, so you are not surprised

These come from testing the workshop on a Mac in December 2026.

- **Training is reproducible on the same machine and software versions.** With the fixed seed, the full run printed step-0 loss `6.6254` (`val 6.5355`), final loss `0.0007` (`val 0.0028`), `seen: [90, 90]`, `new_wording: [89, 90]`, `chat: [6, 6]`, and `multi_turn: [30, 30]`, matching the included `results.json`. Different seeds moved the held-out score between 84 and 89 (and final `val_loss` between `0.0028` and `0.0139`), so a score in the mid-80s on another CPU or PyTorch build is normal. If an attendee’s numbers are wildly different, they probably edited `data.py`.
- **Custom facts work, though very small corpora can hit the vocab cap.** Five facts (with the existing `CHAT` entries) train quickly and score well. If an attendee also trims or removes `CHAT` so only a tiny fact set remains, SentencePiece can fail with a vocabulary-size error—lower `vocab_size` in `train.py` as the README notes.
- **`CHAT` still says “thirty topics”.** Attendees who only change `FACTS` will get that sentence back from “What can you do?”. Lesson 3 tells them to edit it.
- **The exported q8_0 and q4_0 files may not be byte-identical across different llama.cpp builds** (the included files were exported with `b12977`). Their scores match.
- **Quantization visibly affects Q4_0.** Both `f16` and `q8_0` score `89/90` (missing `"Can you define flexbox?"`), while `q4_0` drops to `88/90` (also corrupting `"Describe accessibility to a beginner."`).
- **The system prompt is ignored** and **temperature 1.5 jumps between memorized sentences and fragments** on `"What is Docker?"` (different answers across seeds 1, 2, and 3). Both are planned material for lesson 7, not bugs.

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `couldn't bind HTTP server socket` | Port 8080 is taken, often by an earlier llama-server from the same attendee | `lsof -iTCP:8080 -sTCP:LISTEN` to find it; stop it, or use `--port 8081` and change the URLs |
| `ModuleNotFoundError: No module named 'openai'` | Ran plain `python test_api.py` in an environment that was never synced | Use `uv run test_api.py`, which installs what is missing first |
| `can't open file '…/convert_hf_to_gguf.py'` (from `export.sh`) or `'…/gguf_dump.py'` | llama.cpp’s source is not in `../llama.cpp`, so pre-work was skipped | Clone it as in lesson 4, or copy it from your USB drive |
| `git clone ... --branch b12977` fails | Their llama.cpp is a different build | Use `b` + the build number from `llama-server --version` |
| `llama-quantize not found` from `export.sh` | Neither a llama.cpp build nor Homebrew’s llama.cpp | `brew install llama.cpp`, or build llama.cpp in `../llama.cpp/build` |
| SDK call returns 404 | Wrong base URL | OpenAI SDK: `http://localhost:8080/v1`. Anthropic SDK: `http://localhost:8080` |
| HTTPie says request body and request data “cannot be mixed” | Running HTTPie from a script or editor task, not a terminal | Add `--ignore-stdin` |
| Answers are word salad on every question | The server loaded a model trained for too few steps, such as `STEPS=50` | Retrain with the full 900 steps and export again |

## After the workshop

Point attendees to the communities in [RESOURCES.md](RESOURCES.md) and to lesson 7’s reading list. A good follow-up exercise is to make TinyTutor answer “I don’t know” for unknown topics by adding such examples to `CHAT`, then retrain and re-test—keeping in mind that a handful of examples repeated via `CHAT * 6` mainly teaches refusal for those specific wordings unless paired with varied unseen negatives.

## Slides

The deck is a Slidev project in [`slides/`](slides/), one page per lesson, with the run-of-show times in the speaker notes (press <kbd>p</kbd> for presenter mode).

```
cd slides
pnpm install
pnpm dev          # http://localhost:3030
pnpm build        # static site plus a PDF in slides/dist/
```

The “Ask it live” (lesson 5), “Streaming with fetch” (lesson 6) and “Try the edges live” (lesson 7) slides call TinyTutor from the browser. Start `llama-server` on port 8080 first; llama-server allows cross-origin requests by default, so nothing else is needed. If it is not running, those boxes say so instead of failing silently.
