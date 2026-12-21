---
layout: center
transition: slide-up
hideInToc: true
---

# Call it from code

<TocIcon />

<div mt-2 />

- <a @click="$slidev.nav.next()">Same question, two shapes</a>
- <a @click="$slidev.nav.go($nav.currentPage+2)">What to notice</a>
- <a @click="$slidev.nav.go($nav.currentPage+3)">The SDKs and the base URL</a>
- <a @click="$slidev.nav.go($nav.currentPage+4)">Streaming with fetch</a>
- <a @click="$slidev.nav.go($nav.currentPage+5)">Try it</a>
- <a @click="$slidev.nav.go($nav.currentPage+6)">Check yourself</a>

<!--
2:15 to 2:35. Lesson 6: lessons/0006-call-it-from-code.html
-->

---
hideInToc: true
---

## Same question, two shapes

<div class="grid grid-cols-2 gap-4">
<div>

### OpenAI format

```bash
http :8080/v1/chat/completions \
  model=tinytutor temperature:=0 \
  max_tokens:=80 \
  'messages:=[{"role":"user",
    "content":"What is a closure?"}]'
```

```json
"choices": [{ "message": {
  "content": " A closure is a function that
  keeps access to variables from the
  place it was created." } }],
"usage": { "prompt_tokens": 9,
  "completion_tokens": 28 }
```

</div>
<div>

### Anthropic format

```bash
http :8080/v1/messages \
  x-api-key:local anthropic-version:2023-06-01 \
  model=tinytutor temperature:=0 \
  max_tokens:=80 \
  'messages:=[{"role":"user",
    "content":"What is a closure?"}]'
```

```json
"content": [{ "type": "text",
  "text": " A closure is a function that
  keeps access to variables from the
  place it was created." }],
"stop_reason": "end_turn"
```

</div>
</div>

<!--
Real responses, trimmed. The server ignores the API key, but the SDKs refuse to run without one.
-->

---
hideInToc: true
---

## What to notice

<v-clicks>

- **The answer starts with a space.** The first token is `▁A`, and `▁` means “space before”. Client code trims it.
- **The prompt was 9 tokens.** The 5-token question plus 4 template tokens: `<s>` `<|user|>` `<|end|>` `<|assistant|>`.
- **28 completion tokens.** 27 for the sentence, 1 for `<|end|>`.
- **About 1,000 tokens per second.** Real models are thousands of times bigger, and slower.

</v-clicks>

---
hideInToc: true
---

## The SDKs and the base URL

```py
oa = OpenAI(base_url=f"{root}/v1", api_key="local")       # OpenAI SDK: URL includes /v1
an = Anthropic(base_url=root, api_key="local")            # Anthropic SDK: URL without /v1
```

<v-clicks>

- The OpenAI SDK appends `/chat/completions`, so its base must already end in `/v1`.
- The Anthropic SDK appends `/v1/messages`, so its base must not.
- Get it wrong and you get a **404**.

</v-clicks>

---
hideInToc: true
---

## Streaming with fetch

With `stream: true`, each token arrives as soon as it is chosen, as Server-Sent Events: lines starting with `data:`.

<AskTinytutor question="What is a promise?" api="anthropic" />

<div class="grid grid-cols-2 gap-4 mt-4 text-sm">
<div v-click>

**OpenAI** text is in `choices[0].delta.content`

</div>
<div v-click>

**Anthropic** text is in `delta.text` on `content_block_delta` events

</div>
</div>

<!--
This box is the same loop as client.mjs: fetch, split the stream on newlines, keep the partial last line in a buffer, parse each data: line.
-->

---
hideInToc: true
---

## Try it

```bash
uv run test_api.py http://localhost:8080 tinytutor
node client.mjs "What is React?" http://localhost:8080 tinytutor
```

<v-click>

```text
OpenAI    > A closure is a function that keeps access to variables from the place it was created.
OpenAI      held-out wording: 90/90
Anthropic > A closure is a function that keeps access to variables from the place it was created.
Anthropic   held-out wording: 90/90
```

</v-click>

<Tips type="tip" v-click>

Open `client.mjs` and find the line that splits on `"\n"`. Why does it keep the last partial line in `buffer`?

</Tips>

---
hideInToc: true
---

## Check yourself

**Why does client.mjs keep the last partial line in a buffer?**

- A. The last line always holds the token count
- B. Node needs it to close the HTTP connection
- C. It holds the full answer for printing later
- D. A chunk can stop partway through an event

<Tips type="success" v-click>

**D.** A network chunk can end in the middle of a `data:` line. Keeping the tail joins it with the next chunk before parsing.

</Tips>
