---
layout: center
transition: slide-up
hideInToc: true
---

# Memorizing is not understanding

<div mt-2 />

- <a @click="$slidev.nav.next()">A perfect score that means less than it looks</a>
- <a @click="$slidev.nav.go($nav.currentPage+2)">Four ways to find the edges</a>
- <a @click="$slidev.nav.go($nav.currentPage+3)">Try the edges live</a>
- <a @click="$slidev.nav.go($nav.currentPage+4)">What bigger models change</a>
- <a @click="$slidev.nav.go($nav.currentPage+5)">Your turn</a>

<!--
2:35 to 2:50. Lesson 7: lessons/0007-memorizing-vs-understanding.html. This is the closing discussion.
-->

---
hideInToc: true
---

## A high score that means less than it looks

TinyTutor scored 89/90 on wordings it never trained on. Look how close they are:

| Trained on                 | Tested on                       |
| -------------------------- | ------------------------------- |
| Can you explain {t}?       | Can you **define** {t}?         |
| Explain {t} to a beginner. | **Describe** {t} to a beginner. |
| Please describe {t}.       | Please explain {t} **to me**.   |

<p v-click class="mt-6 text-xl">Even then, “Can you define flexbox?” splices straight into Node.js’s definition. Tolerance is not understanding.</p>

---
hideInToc: true
---

## Four ways to find the edges

Real answers from the included q8_0 model through llama-server.

<v-clicks>

- **Something it never learned.** “What is Docker?” → _I am TinyTutor, a very small language model trained for teaching._
- **Something outside its world.** “What is the capital of France?” → _A is a function that lets a React is a React is a library for building user interfaces from components that update when state changes._
- **A system prompt.** “Answer in French.” + “What is CSS?” → _CSS controls how a page looks, including color, spacing, fonts and layout._
- **High temperature.** 1.5, seeds 1, 2 and 3, “What is Docker?” → three different outputs: a memorized caching sentence and two stitched-together fragments.

</v-clicks>

<Tips type="danger" v-click>

It never says “I don’t know”. Training only rewarded producing one of its sentences, so it produces the nearest one it has.

</Tips>

<!--
France: 14 tokens to spell, including byte token <0x46> for capital "F" (part 1), nothing close to copy, so it loops and splices fragments.
System prompt: the chat template has no slot for it and training never showed one.
Temperature: on Docker the model is uncertain enough that each seed lands on a different memorized sentence or fragment, never "I don't know".
-->

---
hideInToc: true
---

## Try the edges live

<div class="grid grid-cols-3 gap-3">
<AskTinytutor compact question="What is Docker?" />
<AskTinytutor compact question="What is CSS?" system="Answer in French." />
<AskTinytutor compact question="What is Docker?" :temperature="1.5" />
</div>

<!--
Take suggestions from the room for the first box.
-->

---
hideInToc: true
---

## What bigger models change

|               |           TinyTutor |             LLaMA (2023) |
| ------------- | ------------------: | -----------------------: |
| Parameters    |        1.91 million |          7 to 65 billion |
| Training text | about 12,500 tokens | 1 to 1.4 trillion tokens |
| Vocabulary    |                 700 |                   32,000 |

<v-clicks>

- **The loop is the same:** tokens in, scores for the next token out, one token at a time.
- **What changes:** a hundred million times more text, enough to combine patterns instead of replaying whole sentences.
- **What only shrinks:** big models are also trained to always produce a next token. They can still answer confidently when they should not.

</v-clicks>

<p class="opacity-60 text-xs mt-4">Parameters and training tokens: <a href="https://arxiv.org/abs/2302.13971">Touvron et al., 2023</a>. Vocabulary: Hugging Face’s default <code>LlamaConfig</code>.</p>

---
hideInToc: true
---

## Your turn

<v-clicks>

1. Send the four edge cases to your own model.
2. Write one question about your topic that it gets wrong, as close as you can to a trained wording.
3. Share your best failure. Explain it with one idea from today: **tokens**, **loss**, **the chat template** or **quantization**.

</v-clicks>

<!--
Collect three or four failures and explain each with one earlier idea. That is the wrap-up.
-->
