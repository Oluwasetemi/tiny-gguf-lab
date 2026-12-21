# tiny-gguf-lab

Train a 2M-parameter Llama-style model on sample data, export it to GGUF, and call it through OpenAI-style and Anthropic-style APIs.

The trained files are included, so you can skip to step 3.

Running a workshop with this? Start with the [facilitator guide](facilitator-guide.md). The seven lessons are in [`lessons/`](lessons/), beginning with [What a language model does](lessons/0001-what-a-language-model-does.html), with a [glossary](reference/glossary.html) and a one-page [command sheet](reference/commands.html). The slide deck is in [`slides/`](slides/): `cd slides && pnpm install && pnpm dev`. Open them in a browser from a local clone; GitHub shows HTML files as source.

## Setup

Install [uv](https://docs.astral.sh/uv/) and llama.cpp:

    brew install uv llama.cpp

`uv run` creates `.venv` from `pyproject.toml` and `uv.lock` the first time you use it. To create it up front, run `uv sync`. Without uv: `pip install -r requirements.txt`.

## 1. Train (about 4 minutes on two CPU cores)

This overwrites the included model in `tinytutor-hf/`.

    uv run train.py

## 2. Export to GGUF

The converter script lives in the llama.cpp source, so clone it. You do not need to build it: `export.sh` uses Homebrew's `llama-quantize` when `../llama.cpp/build` has none. Pick the tag that matches `llama-server --version` (build 12977 here):

    git clone --depth 1 --branch b12977 https://github.com/ggml-org/llama.cpp ../llama.cpp
    uv add --group export --editable ../llama.cpp/gguf-py
    uv run ./export.sh

If your llama.cpp is somewhere else, run `LLAMA=/path/to/llama.cpp uv run ./export.sh`.

## 3. Serve with one of these

llama.cpp (tested):

    llama-server -m tinytutor-q8_0.gguf --alias tinytutor -c 512 -np 1 --port 8080

LM Studio (commands from its docs, not tested here):

    lms import tinytutor-q8_0.gguf --copy --user-repo local/tinytutor
    lms server start

Load the model in the app and set the context length to 512.

Ollama (from its docs, not tested here):

    ollama create tinytutor -f Modelfile
    ollama run tinytutor "What is React?"

## 4. Call it

    uv run test_api.py http://localhost:8080 tinytutor
    node client.mjs "What is React?" http://localhost:8080 tinytutor

Use port 1234 for LM Studio and 11434 for Ollama.

## Teach it your own topic

Edit `FACTS` in `data.py`, then repeat steps 1 and 2. If training stops with a vocabulary-size error, lower `vocab_size` in `train.py`.

## Limits

It knows 30 facts. Anything else gets a confident wrong answer or word salad. It ignores system prompts and cannot call tools. Its context limit is 512 tokens, and it was trained on sequences of up to 256.
