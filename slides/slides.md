---
title: Tiny GGUF Lab
titleTemplate: '%s - Workshop'
info: |
  Tiny GGUF Lab workshop
  Train a 1.9-million-parameter language model on your laptop, export it to GGUF,
  serve it locally and call it with the OpenAI and Anthropic SDKs.
  Code and lessons: [github.com/Oluwasetemi/tiny-gguf-lab](https://github.com/Oluwasetemi/tiny-gguf-lab)
author: Oluwasetemi
# Offline: no font CDN (Caveat is bundled via @fontsource in style.css) and an inline favicon
fonts:
  provider: none
favicon: "data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🦙</text></svg>"
download: true
exportFilename: tiny-gguf-lab-workshop
browserExporter: true
export:
  format: pdf
  timeout: 60000
  dark: false
  withClicks: false
  withToc: false
class: text-center
highlighter: shiki
drawings:
  persist: false
transition: slide-left
mdc: true
hideInToc: true
selectable: true
lineNumbers: false
overviewSnapshots: false
---

# Tiny [GGUF]{.text-8xl.font-hand.mr-4.text-gradient} Lab

<script setup>
import { useNav } from '@slidev/client'

const base = import.meta.env.BASE_URL
// The PDF is the download, so it gets no download button.
const { isPrintMode } = useNav()
</script>

Train, ship and call your own language model, on your laptop

<div class="pt-12">
  <span @click="$slidev.nav.next" class="px-2 py-1 rounded cursor-pointer" hover="bg-white bg-opacity-10">
    You call LLM APIs every day. Today you build the thing behind one. Press <kbd>space</kbd> on your keyboard <carbon:arrow-right class="inline"/>
  </span>
</div>

<div class="abs-br m-6 flex gap-2">
  <button @click="$slidev.nav.openInEditor()" title="Open in Editor" class="text-xl slidev-icon-btn opacity-50 !border-none !hover:text-white">
    <carbon:edit />
  </button>
  <a href="https://github.com/Oluwasetemi/tiny-gguf-lab" target="_blank" aria-label="GitHub" title="Open in GitHub"
    class="text-xl slidev-icon-btn opacity-50 !border-none !hover:text-white">
    <carbon-logo-github />
  </a>
  <a v-if="!isPrintMode" :href="base + 'export'" target="_blank" aria-label="Download" title="Download PDF or PPTX version of the slide"
    class="text-xl slidev-icon-btn opacity-50 !border-none !hover:text-white">
    <carbon-download />
  </a>
</div>

<!--
0:00. Welcome. Before anything else, check every laptop has run `uv sync` and `llama-server --version`, and has llama.cpp's source in `../llama.cpp`.
Pair anyone whose setup failed with a neighbour; fix installs during part 1, not now.
-->

---
hideInToc: true
---

# Table of contents

<script setup>
import { useNav } from '@slidev/client'

// Lessons and the command sheet are copied into public/ by `pnpm dev` and `pnpm build`.
// The exported PDF has no server behind it, so there they point to the repository.
const { isPrintMode } = useNav()
const base = import.meta.env.BASE_URL
const repo = 'https://github.com/Oluwasetemi/tiny-gguf-lab/tree/main/'
const lessons = isPrintMode.value ? repo + 'lessons' : base + 'lessons/0001-what-a-language-model-does.html'
const commands = isPrintMode.value ? repo + 'reference' : base + 'reference/commands.html'
</script>

<Toc columns="2" minDepth="1" maxDepth="1"></Toc>

<div class="flex gap-3 mt-6">
  <a href="https://github.com/Oluwasetemi/tiny-gguf-lab" target="_blank" class="px-4 py-2 rounded-lg bg-blue-500/10 border border-blue-500/30 text-blue-400 text-sm cursor-pointer hover:bg-blue-500/20 transition-colors flex items-center gap-1.5 no-underline"><span class="i-mdi-github inline-block" /> Repository</a>
  <a :href="lessons" target="_blank" class="px-4 py-2 rounded-lg bg-green-500/10 border border-green-500/30 text-green-400 text-sm cursor-pointer hover:bg-green-500/20 transition-colors flex items-center gap-1.5 no-underline"><span class="i-mdi-book-open-variant inline-block" /> Lessons</a>
  <a :href="commands" target="_blank" class="px-4 py-2 rounded-lg bg-purple-500/10 border border-purple-500/30 text-purple-400 text-sm cursor-pointer hover:bg-purple-500/20 transition-colors flex items-center gap-1.5 no-underline"><span class="i-mdi-console inline-block" /> Command sheet</a>
</div>

---
hideInToc: true
---

# What we build today

One model, all the way from data to an API call.

```mermaid {scale: 0.62}
flowchart LR
  A[data.py<br/>your facts] -->|uv run train.py| B[tinytutor-hf/<br/>1,905,600 weights]
  B -->|uv run ./export.sh| C[tinytutor-q8_0.gguf<br/>2.0 MB]
  C -->|llama-server| D[localhost:8080]
  D --> E[OpenAI SDK]
  D --> F[Anthropic SDK]
  D --> G[fetch in Node]
```

<v-clicks>

- **TinyTutor** is a real Llama-architecture model, just tiny: 4 layers, 700-token vocabulary.
- It trains in under a minute on a laptop CPU. No GPU, no accounts, no API keys.
- It knows 30 web-dev facts. Everything else it gets confidently wrong, and that is part of the lesson.

</v-clicks>

<!--
Walk the arrows left to right; each arrow is one part of today. Point out that the last three boxes are the same SDKs they already use for hosted models.
-->

---
hideInToc: true
---

# Pre-flight check

Run these in the project folder. You did them as pre-work.

```bash
uv sync                   # Python packages, about 850 MB (mostly PyTorch)
llama-server --version    # note the build number, e.g. 12977
node --version            # 20 or later
ls ../llama.cpp/gguf-py   # llama.cpp source, cloned in pre-work
```

<Tips type="tip">

No output, or an error? Pair up with your neighbour for now. We fix installs while part 1 runs.

</Tips>

<!--
Ask for hands: who saw a build number? Anyone not on 12977 uses their own number as the git tag in part 4.
-->

---
name: Tokens
layout: center
---

<h1 flex="~ col">
<div text-2xl origin-top-left transition duration-500 :class="$clicks <= 2 ? 'scale-150' : 'op50'">
  <span v-click>What a language </span>
  <span>model does</span>
  <sup v-click>tokens, vocabulary, next-token prediction</sup>
</div>
<div mt1 forward:delay-300 v-click>Text in, one token at a time out 🔤</div>
</h1>

---
src: ./pages/tokens.md
---

---
name: Training
layout: center
---

<h1 flex="~ col">
<div text-2xl origin-top-left transition duration-500 :class="$clicks <= 2 ? 'scale-150' : 'op50'">
  <span v-click>Train </span>
  <span>TinyTutor</span>
  <sup v-click>parameters, loss, steps</sup>
</div>
<div mt1 forward:delay-300 v-click>From 1.9 million random numbers to a model in under a minute 🏋️</div>
</h1>

---
src: ./pages/training.md
---

---
name: Your own facts
layout: center
---

<h1 flex="~ col">
<div text-2xl origin-top-left transition duration-500 :class="$clicks <= 2 ? 'scale-150' : 'op50'">
  <span v-click>Teach it </span>
  <span>your own facts</span>
  <sup v-click>data.py, chat template</sup>
</div>
<div mt1 forward:delay-300 v-click>Your topic, your model ✍️</div>
</h1>

---
src: ./pages/your-own-facts.md
---

---
layout: center
hideInToc: true
---

# Break ☕

10 minutes. Leave your terminal where it is.

<!--
1:25. Ten minutes. While they are away, check the room: anyone whose training failed?
-->

---
name: GGUF and quantization
layout: center
---

<h1 flex="~ col">
<div text-2xl origin-top-left transition duration-500 :class="$clicks <= 2 ? 'scale-150' : 'op50'">
  <span v-click>GGUF and </span>
  <span>quantization</span>
  <sup v-click>f16, Q8_0, Q4_0</sup>
</div>
<div mt1 forward:delay-300 v-click>One file, a third of the size, and you can see where 4-bit slips 📦</div>
</h1>

---
src: ./pages/gguf-and-quantization.md
---

---
name: Serving
layout: center
---

<h1 flex="~ col">
<div text-2xl origin-top-left transition duration-500 :class="$clicks <= 2 ? 'scale-150' : 'op50'">
  <span v-click>Serve it </span>
  <span>locally</span>
  <sup v-click>llama-server, routes, flags</sup>
</div>
<div mt1 forward:delay-300 v-click>Your model behind an HTTP API 🖥️</div>
</h1>

---
src: ./pages/serving.md
---

---
name: Calling from code
layout: center
---

<h1 flex="~ col">
<div text-2xl origin-top-left transition duration-500 :class="$clicks <= 2 ? 'scale-150' : 'op50'">
  <span v-click>Call it </span>
  <span>from code</span>
  <sup v-click>HTTP, OpenAI SDK, Anthropic SDK, fetch</sup>
</div>
<div mt1 forward:delay-300 v-click>The same SDKs you use for hosted models 🔌</div>
</h1>

---
src: ./pages/calling-from-code.md
---

---
name: Limits
layout: center
---

<h1 flex="~ col">
<div text-2xl origin-top-left transition duration-500 :class="$clicks <= 2 ? 'scale-150' : 'op50'">
  <span v-click>Memorizing is not </span>
  <span>understanding</span>
  <sup v-click>off-topic, system prompts, temperature, scale</sup>
</div>
<div mt1 forward:delay-300 v-click>Find where it breaks, and why 🧪</div>
</h1>

---
src: ./pages/limits.md
---

---
layout: center
hideInToc: true
---

# Where to keep going

<div class="text-left mt-6">

- Lessons, glossary and command sheet: [github.com/Oluwasetemi/tiny-gguf-lab](https://github.com/Oluwasetemi/tiny-gguf-lab)
- [r/LocalLLaMA](https://www.reddit.com/r/LocalLLaMA/): running real models on your own machine
- [llama.cpp discussions](https://github.com/ggml-org/llama.cpp/discussions): GGUF, quantization, the server
- [3Blue1Brown, “But what is a GPT?”](https://www.3blue1brown.com/lessons/gpt) and [Karpathy, “Let’s build GPT”](https://youtu.be/kCc8FmEb1nY): what happens inside

</div>

<Tips type="success">

Homework: try making TinyTutor say “I don’t know” for topics it never learned by adding varied examples to `CHAT` in `data.py`, retraining, and testing on unknown topics you did not add.

</Tips>

<!--
2:50. Close. Point to the repo for the lessons; they are the take-home version of today.
-->

---
layout: center
hideInToc: true
---

# Thank [you]{.text-8xl.font-hand.text-gradient}

[github.com/Oluwasetemi/tiny-gguf-lab](https://github.com/Oluwasetemi/tiny-gguf-lab)
