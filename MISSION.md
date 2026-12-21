# Mission: run your own language model, end to end

## Why
Web developers call LLM APIs every day without seeing what is behind them. In one 2–3 hour workshop, each attendee trains a tiny model on facts they choose, packs it into the same file format real local models use, and calls it with the same SDKs they use for hosted models. After that, “the model” is something they have built and taken apart, not a black box.

## Success looks like
- Explain, using TinyTutor’s real tokens, how a model turns a question into an answer one token at a time.
- Train TinyTutor on their own facts and read the loss curve to tell whether it learned.
- Export it to GGUF and explain what Q8_0 and Q4_0 do to its weights.
- Serve it with llama-server and call it through raw HTTP, the OpenAI SDK, the Anthropic SDK and a streaming `fetch` loop.
- Show where it fails, and say which of those failures bigger models fix and which they only shrink.

## Constraints
- Audience: web developers who know JavaScript or Python and HTTP APIs, with no machine-learning background.
- 2–3 hours, hands-on, on attendees’ own laptops. Install steps are pre-work, because the Python packages are a large download.
- Everything runs offline on a laptop CPU. No GPU, no accounts, no API keys.
- Tested on macOS with Homebrew. Linux and Windows attendees need llama.cpp from its release page or their package manager.

## Out of scope
- How attention and transformer layers work inside. The lessons point to 3Blue1Brown for that.
- Fine-tuning existing large models, RAG, tool calling and agents.
- GPUs, cloud training, and choosing between hosted model providers.
