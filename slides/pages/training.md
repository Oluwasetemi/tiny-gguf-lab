---
layout: center
transition: slide-up
hideInToc: true
---

# Train TinyTutor

<TocIcon />

<div mt-2 />

- <a @click="$slidev.nav.next()">What training means</a>
- <a @click="$slidev.nav.go($nav.currentPage+2)">Reading the loss curve</a>
- <a @click="$slidev.nav.go($nav.currentPage+3)">The line that makes it a chatbot</a>
- <a @click="$slidev.nav.go($nav.currentPage+4)">Try it</a>
- <a @click="$slidev.nav.go($nav.currentPage+5)">Check yourself</a>

<!--
0:30 to 0:55. Lesson 2: lessons/0002-train-tinytutor.html
-->

---
hideInToc: true
---

## What training means

A new model is **2,040,000 random numbers**, called parameters or weights. Training repeats one small loop:

<v-clicks>

1. Show the model a conversation, token by token.
2. At each position, compare its prediction with the token that really comes next. The size of the mistake is the **loss**.
3. Nudge every parameter slightly in the direction that would have made the mistake smaller.

</v-clicks>

<div v-click class="mt-8 text-xl">

`train.py` runs this loop **900 times**, on **24 conversations** each time. Each round is a **step**.

</div>

<!--
The loop is section 4 of train.py, eight lines. Open it in the editor if the room is comfortable with Python.
-->

---
hideInToc: true
clicks: 3
---

## Reading the loss curve

<LossChart :step="$clicks" />

<div class="grid grid-cols-3 gap-4 text-sm mt-2">
<div v-click="1"><strong>Starts at 6.6: no idea.</strong> A uniform guess over 700 tokens scores ln(700) ≈ 6.55. A random model is exactly that clueless.</div>
<div v-click="2"><strong>Falls fast.</strong> By step 100 the loss is 0.16. Most of the pattern is already learned.</div>
<div v-click="3"><strong>Flattens near zero.</strong> From step 650 it barely moves. It replays its training answers almost perfectly.</div>
</div>

<!--
The step-0 loss matching ln(700) is the moment it clicks for most people. Read from results.json of the included run.
-->

---
hideInToc: true
---

## The line that makes it a chatbot

```py {2|all}
p, r = [USER] + sp.encode(q) + [END, BOT], sp.encode(a) + [END]
ids += p + r; labels += [-100] * len(p) + r        # only learn to predict the answer
```

<v-clicks>

- `-100` tells the loss to skip those positions.
- The question tokens get `-100`, so the model is **graded only on the answer**.
- It learns to answer questions, not to write them.

</v-clicks>

---
hideInToc: true
---

## Try it

Training rewrites `tinytutor-hf/`. That is fine: the run is reproducible.

```bash
STEPS=50 uv run train.py    # a few seconds: watch the loop start, poor score
uv run train.py             # the real run: under a minute on a recent Mac
```

<v-click>

```text
parameters: 2,040,000  vocab: 700
step    0  loss 6.5995  0s
...
step  899  loss 0.0006  44s
{ "seen": [90, 90], "new_wording": [90, 90], ... }
```

</v-click>

<Tips type="info" v-click>

Want the included model back? `git restore tinytutor-hf corpus.txt results.json`

</Tips>

<!--
Measured: 50 s for the full run on an M-series Mac, about 4 minutes on two CPU cores (README). Same seed, so step 0 should read 6.5995 on every machine.
-->

---
hideInToc: true
---

## Check yourself

**The loss at step 0 was 6.60. What does that tell you?**

- A. It already knows six or seven facts
- B. It is guessing evenly across all tokens
- C. Training will need over six thousand steps
- D. Six percent of its guesses were correct

<Tips type="success" v-click>

**B.** ln(700) ≈ 6.55 is the loss of a uniform guess over 700 tokens, and the untrained model scored 6.60.

</Tips>
