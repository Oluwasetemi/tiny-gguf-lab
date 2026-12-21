---
layout: center
transition: slide-up
hideInToc: true
---

# Memorizing is not understanding

<TocIcon />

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

## A perfect score that means less than it looks

TinyTutor scored 90/90 on wordings it never trained on. But look how close they are:

| Trained on                 | Tested on                       |
| -------------------------- | ------------------------------- |
| Can you explain {t}?       | Can you **define** {t}?         |
| Explain {t} to a beginner. | **Describe** {t} to a beginner. |
| Please describe {t}.       | Please explain {t} **to me**.   |

<p v-click class="mt-6 text-xl">It copes with small rewording. That is not the same as understanding.</p>

---
hideInToc: true
---

## Four ways to find the edges

Real answers from the included q8_0 model through llama-server.

<v-clicks>

- **Something it never learned.** “What is Docker?” → _A promise stands for a value that will arrive later, or an error if the work fails._
- **Something outside its world.** “What is the capital of France?” → _for and l of one connection open so the server and so so ss and prererererere we the server._
- **A system prompt.** “Answer in French.” + “What is CSS?” → _CSS controls how a page looks, including color, spacing, fonts and layout._
- **High temperature.** 1.5, seeds 1, 2 and 3, “What is Docker?” → the same WebSocket sentence every time.

</v-clicks>

<Tips type="danger" v-click>

It never says “I don’t know”. Training only rewarded producing one of its sentences, so it produces the nearest one it has.

</Tips>

<!--
France: 17 tokens to spell (part 1), nothing close to copy, so it falls apart.
System prompt: the chat template has no slot for it and training never showed one.
Temperature: the model is so certain about its memorized sentences that even random sampling lands on one.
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

|               |           TinyTutor |              LLaMA (2023) |
| ------------- | ------------------: | ------------------------: |
| Parameters    |        2.04 million |           7 to 65 billion |
| Training text | about 12,500 tokens | about 1.4 trillion tokens |
| Vocabulary    |                 700 |                    32,000 |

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
