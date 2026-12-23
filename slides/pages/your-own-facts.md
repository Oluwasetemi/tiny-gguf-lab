---
layout: center
transition: slide-up
hideInToc: true
---

# Teach it your own facts

<div mt-2 />

- <a @click="$slidev.nav.next()">Where the facts live</a>
- <a @click="$slidev.nav.go($nav.currentPage+2)">What the model actually sees</a>
- <a @click="$slidev.nav.go($nav.currentPage+3)">Swap in your topic</a>
- <a @click="$slidev.nav.go($nav.currentPage+4)">Train and read the score</a>
- <a @click="$slidev.nav.go($nav.currentPage+5)">Check yourself</a>

<!--
0:55 to 1:25. Lesson 3: lessons/0003-teach-it-your-own-facts.html. The longest hands-on block: walk the room.
-->

---
hideInToc: true
---

## Where the facts live

Everything TinyTutor knows comes from `data.py`.

| Name      | Holds                                         | Count |
| --------- | --------------------------------------------- | ----- |
| `FACTS`   | topic and its one-sentence answer             | 30    |
| `TRAIN_Q` | question wordings, with `{t}` for the topic   | 12    |
| `CHAT`    | small talk: greetings, “Who are you?”, thanks | 6     |

<v-clicks>

- Every fact × every wording: 30 × 12 = **360** question-and-answer pairs.
- Plus small talk repeated 6 times: **396** pairs, about **12,500 tokens**. The tokenizer trains on the 400 deduplicated lines so repeated answers do not skew merges.

</v-clicks>

---
hideInToc: true
---

## What the model actually sees

Each pair is wrapped in special tokens that mark who is speaking: the **chat template**.

<div class="my-8">
<TokenStrip size="1.3rem" :tokens="['!<s>:1', '!<|user|>:3', '▁What:278', '▁is:273', '▁React:422', '?:674', '!<|end|>:5', '!<|assistant|>:4']" />
</div>

<v-clicks>

- Purple chips are special tokens: start, user turn, end of turn, assistant turn.
- The model learned to start answering right after `<|assistant|>` and to stop with `<|end|>`.
- The template is saved in `tokenizer_config.json` and copied into the GGUF, so every server builds this exact prompt.

</v-clicks>

<Tips type="danger" v-click>

The template is a contract. Format the prompt any other way and TinyTutor sees a pattern it has never seen.

</Tips>

---
hideInToc: true
---

## Swap in your topic

Replace `FACTS` with 5 to 10 facts you know well. One plain sentence each.

````md magic-move
```py
FACTS = {
 "HTML": "HTML gives a web page its structure using elements such as headings, links and forms.",
 "CSS": "CSS controls how a page looks, including color, spacing, fonts and layout.",
 "JavaScript": "JavaScript adds behavior to a page, such as reacting to clicks and loading data.",
 # ... 27 more
}
```

```py
FACTS = {
 "Vite": "Vite is a build tool that serves your code fast during development and bundles it for production.",
 "pnpm": "pnpm is a package manager that stores each package once on disk and links it into projects.",
 "a monorepo": "A monorepo keeps several related projects in one repository so they can share code.",
}
```
````

<v-clicks>

- Write the topic as it reads after “What is”: `"a monorepo"`, not `"monorepo"`.
- In `CHAT`, change the answer to “What can you do?”. It still says “thirty web development topics”, and the model repeats it word for word.

</v-clicks>

<!--
Most mistakes here are topic names that do not read well after "What is".
-->

---
hideInToc: true
---

## Train and read the score

```bash
uv run train.py
```

<v-click>

With five facts (the three above plus two more) we got, in about 35 seconds:

```json
"seen": [15, 15],
"new_wording": [15, 15],
"off_topic": {
  "What is Docker?": "Hello! Ask me about a web development topic.",
  "What is the capital of France?": "I can give short definitions of thirty web development topics."
}
```

</v-click>

<Tips type="tip" v-click>

Look at `off_topic`. Why does it answer at all instead of saying it does not know? Hold that thought until part 7.

</Tips>

---
hideInToc: true
---

## Check yourself

**Why must the server use the same chat template as training?**

- A. The template holds all of the weights
- B. Servers reject any prompt without a template
- C. The model only knows that token pattern
- D. Templates make the answers come out faster

<Tips type="success" v-click>

**C.** The model only ever saw answers begin after `<|assistant|>`, so the server must build exactly that prompt.

</Tips>
