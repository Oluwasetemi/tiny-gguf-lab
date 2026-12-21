# tiny-gguf-lab resources

Sources the lessons cite. Each was checked while writing them in December 2026. Facts measured on this project itself, such as file sizes, scores, token splits and timings, come from running its code, and the lesson says so where they appear.

## Knowledge

- [Video: “But what is a GPT? Visual intro to transformers”, 3Blue1Brown](https://www.3blue1brown.com/lessons/gpt)
  Visual explanation of next-token prediction, embeddings and softmax with temperature. Use for: lesson 1, and temperature in lesson 7.
- [Paper: “SentencePiece: A simple and language independent subword tokenizer” by Kudo & Richardson, 2018](https://arxiv.org/abs/1808.06226)
  The tokenizer library TinyTutor trains in `train.py`. Use for: lesson 1, where tokenizers come from.
- [Course: Hugging Face LLM Course, “Byte-Pair Encoding tokenization”](https://huggingface.co/learn/llm-course/chapter6/5)
  Step-by-step BPE walkthrough. Use for: lesson 1, attendees who want to see merges happen.
- [Code and lecture: Andrej Karpathy, minbpe](https://github.com/karpathy/minbpe)
  Minimal BPE implementation with the “Let’s build the GPT Tokenizer” lecture. Use for: going deeper on tokens after lesson 1.
- [Video: Andrej Karpathy, “Let’s build GPT: from scratch, in code, spelled out”](https://youtu.be/kCc8FmEb1nY)
  Builds the predict–measure–nudge training loop from scratch. Use for: lesson 2.
- [Docs: Hugging Face Transformers, “Chat templates”](https://huggingface.co/docs/transformers/en/chat_templating)
  How conversations are wrapped in special tokens, and `add_generation_prompt`. Use for: lesson 3.
- [Spec: GGUF file format, ggml repository](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md)
  The authoritative layout of a `.gguf` file. Use for: lesson 4.
- Source: llama.cpp at tag `b12977`, files `ggml/src/ggml-common.h` and `ggml/src/ggml-quants.c`
  Block layouts and rounding rules for Q8_0, Q4_0 and Q4_K. The lesson 4 demo copies `quantize_row_q8_0_ref` and `quantize_row_q4_0_ref`. `llama-quantize --help` gives the Llama-3-8B sizes and perplexity figures. Use for: lesson 4.
- [Docs: llama-server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)
  Every route and flag, including `/v1/chat/completions`, `/v1/messages`, `/tokenize` and the built-in Llama Chat page. Use for: lessons 5 and 6.
- [Article: “New in llama.cpp: Anthropic Messages API”, Hugging Face blog](https://huggingface.co/blog/ggml-org/anthropic-messages-api-in-llamacpp)
  How llama-server serves the Anthropic format next to the OpenAI one. Use for: lesson 6.
- [Docs: HTTPie CLI](https://httpie.io/docs/cli)
  Request syntax used in lessons 5–7 (`:8080` shorthand, `name:=json`). Use for: anyone new to HTTPie.
- [Docs: uv, “Working on projects”](https://docs.astral.sh/uv/guides/projects/)
  `uv sync`, `uv run` and dependency groups. `uv run --with-editable` lends lesson 4 the `gguf-dump` tool. Use for: setup and pre-work.
- [Paper: “LLaMA: Open and Efficient Foundation Language Models” by Touvron et al., 2023](https://arxiv.org/abs/2302.13971)
  Parameter counts and training-data size for the scale comparison. Use for: lesson 7.

## Wisdom (Communities)

- [r/LocalLLaMA](https://www.reddit.com/r/LocalLLaMA/)
  The largest community for running models on your own hardware. Use for: choosing real models and quantizations after the workshop.
- [llama.cpp GitHub Discussions](https://github.com/ggml-org/llama.cpp/discussions)
  Maintainers and power users. Use for: GGUF, quantization and llama-server questions.
- [Hugging Face Forums](https://discuss.huggingface.co/)
  Use for: training, tokenizers and the `transformers` library.

## Gaps

- No short, beginner-level primary source on quantization exists. Lesson 4 relies on llama.cpp source code plus its own demo.
- The LM Studio and Ollama paths in the README are untested.
