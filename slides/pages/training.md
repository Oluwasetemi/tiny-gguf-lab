---
layout: center
transition: slide-up
hideInToc: true
---

# Train TinyTutor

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

A new model is **1,905,600 random numbers**, called parameters or weights (with tied input and output embeddings). Training repeats one small loop:

<v-clicks>

1. Show the model a conversation, token by token.
2. At each position, compare its prediction with the token that really comes next. The size of the mistake is the **loss**.
3. Nudge every parameter slightly in the direction that would have made the mistake smaller.

</v-clicks>

<div v-click class="mt-8 text-xl">

`train.py` runs this loop **900 times**, on **24 conversations** each time. Each round is a **step**.

</div>

<!--
The `for` loop in section 4 of train.py is seven lines. Open it in the editor if the room is comfortable with Python.
-->

---
hideInToc: true
clicks: 3
---

## Reading the loss curve

<LossChart :step="$clicks" />

<div class="grid grid-cols-3 gap-4 text-sm mt-2">
<div v-click="1"><strong>Starts near 6.6: no idea.</strong> A uniform guess over 700 tokens scores ln(700) ≈ 6.55. A random model is exactly that clueless.</div>
<div v-click="2"><strong>Falls fast.</strong> By step 100 training loss is 0.26 and held-out validation loss is 0.17.</div>
<div v-click="3"><strong>A gap opens near zero.</strong> By step 899 train is 0.0007 while val is 0.0028—4× higher, matching the 89/90 score.</div>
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
return p + r, [-100] * len(p) + r                      # only learn to predict the answer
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
parameters: 1,905,600  vocab: 700
step    0  loss 6.6254  val 6.5355  0s
...
step  899  loss 0.0007  val 0.0028  43s
{ "seen": [90, 90], "new_wording": [89, 90], "chat": [6, 6], "multi_turn": [30, 30], ... }
```

</v-click>

<Tips type="info" v-click>

Want the included model back? `git restore tinytutor-hf tinytutor-*.gguf corpus.txt results.json`

</Tips>

<!--
Measured: 43 s for the full run on an M-series Mac with length-bucketed batching. Same seed, so step 0 reads `6.6254` / `val 6.5355` on the same platform and PyTorch version.
-->

---
hideInToc: true
---

## Check yourself

**The loss at step 0 was 6.63. What does that tell you?**

- A. It already knows six or seven facts
- B. It is guessing evenly across all tokens
- C. Training will need over six thousand steps
- D. Six percent of its guesses were correct

<Tips type="success" v-click>

**B.** ln(700) ≈ 6.55 is the loss of a uniform guess over 700 tokens, and the untrained model scored 6.63.

</Tips>
