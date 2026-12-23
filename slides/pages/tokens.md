---
layout: center
transition: slide-up
hideInToc: true
---

# What a language model does

<div mt-2 />

- <a @click="$slidev.nav.next()">Text becomes numbers</a>
- <a @click="$slidev.nav.go($nav.currentPage+2)">Words it never saw</a>
- <a @click="$slidev.nav.go($nav.currentPage+3)">Next token, again and again</a>
- <a @click="$slidev.nav.go($nav.currentPage+4)">Try it</a>
- <a @click="$slidev.nav.go($nav.currentPage+5)">Check yourself</a>

<!--
0:10 to 0:30. Lesson 1 in the repo: lessons/0001-what-a-language-model-does.html
-->

---
hideInToc: true
---

## Text becomes numbers

A model cannot read letters. A **tokenizer** cuts text into pieces called **tokens**, and swaps each one for its number in a fixed list, the **vocabulary**.

<div class="my-10 text-center">
<TokenStrip size="2rem" :tokens="['▁What:278', '▁is:273', '▁React:422', '?:674']" />
</div>

<v-clicks>

- “What is React?” is four tokens. The model only ever sees `278 273 422 674`.
- `▁` means “a space before this piece”.
- TinyTutor’s vocabulary has **700** tokens, learned from its own training text by `train.py`.

</v-clicks>

<Tips type="info" v-click>

TinyTutor’s tokenizer is SentencePiece with byte-pair encoding: it keeps merging the most frequent neighbouring pieces until it has 700. [Kudo & Richardson, 2018](https://arxiv.org/abs/1808.06226)

</Tips>

---
hideInToc: true
---

## Words it never saw

Frequent words become one token. Unfamiliar ones shatter into fragments.

<div class="flex flex-col gap-5 mt-8">
<div><TokenStrip :tokens="['▁Explain:296', '▁flexbox:491', '▁to:281', '▁a:262', '▁beginner:359', '.:663']" /></div>
<div v-click><TokenStrip :tokens="['▁What:278', '▁is:273', '▁D:306', 'oc:409', 'ke:362', 'r:661', '?:674']" /></div>
<div v-click><TokenStrip :tokens="['▁What:278', '▁is:273', '▁the:364', '▁c:272', 'a:654', 'p:666', 'it:282', 'al:524', '▁of:312', '▁:652', '!<0x46>:76', 'ran:613', 'ce:514', '?:674']" /></div>
</div>

<p v-click class="mt-8">“Docker” never appears in training, so it costs four fragments. “What is the capital of France?” costs <strong>14</strong>—even falling back to raw byte <code>&lt;0x46&gt;</code> for capital “F”. Remember this one: it comes back in part 7.</p>

<!--
Live: run the tokenizer one-liner from the next-but-one slide with "What is Docker?" so they see it shatter on a real terminal.
-->

---
hideInToc: true
clicks: 27
---

## Next token, again and again

The model scores all 700 tokens and the server picks one, adds it to the end, and asks again. It stops at `<|end|>`.

<div class="my-8">
<TokenStrip :shown="$clicks" :tokens="['▁React:422', '▁is:273', '▁a:262', '▁l:550', 'ib:408', 'ra:502', 'r:661', 'y:677', '▁for:459', '▁building:587', '▁u:496', 'ser:499', '▁interfa:586', 'ces:396', '▁from:538', '▁component:392', 's:659', '▁that:470', '▁update:585', '▁w:303', 'he:316', 'n:658', '▁state:423', '▁chang:542', 'es:274', '.:663', '!<|end|>:5']" />
</div>

<div class="text-xl">
Prediction <strong>{{ Math.min($clicks, 27) }}</strong> of 27
</div>

<p class="opacity-70 mt-4">The answer is never stored whole. It is rebuilt one choice at a time. With <code>temperature: 0</code> the server always takes the top-scoring token, so the answer comes out the same every time.</p>

<!--
Click through slowly for the first five tokens, then fast. Every chip is one full run of the model.
-->

---
hideInToc: true
---

## Try it

Split a sentence of your own into tokens:

```bash
uv run python -c "import sentencepiece as s; sp = s.SentencePieceProcessor(model_file='tinytutor-hf/tokenizer.model'); print(sp.encode('What is pnpm?', out_type=str))"
```

```text
['▁What', '▁is', '▁p', 'n', 'p', 'm', '?']
```

<v-clicks>

1. Try a topic TinyTutor knows, like `What is CORS?`, and count the pieces.
2. Drop `out_type=str` to see the numbers the model actually receives.

</v-clicks>

---
hideInToc: true
---

## Check yourself

**Why does “Docker” become four tokens but “React” only one?**

- A. Docker is a much longer word
- B. Capital letters split every word apart
- C. React appeared in the training text
- D. The tokenizer favours web development keywords

<Tips type="success" v-click>

**C.** The tokenizer only has whole pieces for text it saw while training. Unfamiliar words fall back to small fragments.

</Tips>

<!--
Ask the room to vote before revealing. Same question as lesson 1's quiz.
-->
