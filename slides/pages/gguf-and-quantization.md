---
layout: center
transition: slide-up
hideInToc: true
---

# GGUF and quantization

<div mt-2 />

- <a @click="$slidev.nav.next()">One file a server can load</a>
- <a @click="$slidev.nav.go($nav.currentPage+2)">What quantization does</a>
- <a @click="$slidev.nav.go($nav.currentPage+3)">See it on real weights</a>
- <a @click="$slidev.nav.go($nav.currentPage+4)">Does it hurt the answers?</a>
- <a @click="$slidev.nav.go($nav.currentPage+5)">Try it</a>
- <a @click="$slidev.nav.go($nav.currentPage+6)">Check yourself</a>

<!--
1:35 to 2:00. Lesson 4: lessons/0004-gguf-and-quantization.html
-->

---
hideInToc: true
---

## One file a server can load

Training leaves a Hugging Face folder. llama.cpp, LM Studio and Ollama want a single **GGUF** file: metadata, tokenizer and every weight.

| File                  | Each weight stored as                    |   Size | Held-out score |
| --------------------- | ---------------------------------------- | -----: | -------------: |
| `tinytutor-f16.gguf`  | 16-bit float                             | 3.8 MB |          89/90 |
| `tinytutor-q8_0.gguf` | 8-bit whole number + shared scale per 32 | 2.0 MB |          89/90 |
| `tinytutor-q4_0.gguf` | 4-bit whole number + shared scale per 32 | 1.2 MB |          88/90 |

<p v-click class="mt-6 text-xl">A third of the size—Q8_0 holds steady, Q4_0 loses one extra answer.</p>

<!--
Scores measured by running test_api.py against each file through llama-server.
-->

---
hideInToc: true
---

## What quantization does

Cut the weights into **blocks of 32**. The biggest weight in the block sets one **scale**. Every weight is stored as a whole number of scale-steps.

<div class="grid grid-cols-2 gap-8 mt-6">
<div v-click>

### Q8_0

- whole numbers from −127 to 127
- 32 × 1 byte + 2-byte scale = **34 bytes**
- **8.5 bits** per weight

</div>
<div v-click>

### Q4_0

- whole numbers from −8 to 7
- 32 × ½ byte + 2-byte scale = **18 bytes**
- **4.5 bits** per weight

</div>
</div>

<p v-click class="opacity-70 mt-6 text-sm">Source: <code>block_q8_0</code> and <code>block_q4_0</code> in llama.cpp’s <code>ggml-common.h</code>; rounding in <code>quantize_row_q8_0_ref</code> and <code>quantize_row_q4_0_ref</code>.</p>

---
hideInToc: true
---

## See it on real weights

Grey sticks: TinyTutor’s trained weights. Dots: what the server reads back. Predict first: under Q4_0, which block loses the most weights to zero?

<QuantDemo />

<!--
Ask for predictions before switching to Q4_0. Answer: block 1136 loses 12 of 32 to zero; the others 0 to 4. One big weight stretches the shared scale.
-->

---
hideInToc: true
---

## Does it hurt the answers?

<v-clicks>

- For TinyTutor’s 90 test questions: **Q8_0 matches f16 (89/90)**, both missing “Can you define flexbox?”.
- **Q4_0 drops to 88/90**, turning “Describe accessibility to a beginner.” into _“Accessibility means building pages that people with disabilities in rowesy web page.”_
- On big models the cost is measurable. From `llama-quantize --help`, for Llama-3-8B:

</v-clicks>

<div v-click>

| Format |    Size | Quality loss (perplexity) |
| ------ | ------: | ------------------------: |
| Q8_0   | 7.96 GB |                   +0.0026 |
| Q4_0   | 4.34 GB |                   +0.4685 |

</div>

<Tips type="info" v-click>

Q4_0 is not all 4-bit: llama.cpp keeps the 9 normalization tensors at 32-bit and the tied embedding/output table (`token_embd.weight`) at Q8_0.

</Tips>

---
hideInToc: true
---

## Try it

You cloned llama.cpp’s source in pre-work. No network needed from here.

```bash
uv run ./export.sh
uv run python ../llama.cpp/gguf-py/gguf/scripts/gguf_dump.py \
  tinytutor-q4_0.gguf | head -40
```

<v-click>

In the dump, find `tokenizer.chat_template` and the type of each tensor: `Q4_0`, `Q8_0`, `F32`.

</v-click>

<!--
Anyone who skipped pre-work: git clone --depth 1 --branch b12977 https://github.com/ggml-org/llama.cpp ../llama.cpp, or copy it from your USB drive. Exported q8_0/q4_0 files may not be byte-identical across different llama.cpp builds (the included files were exported with b12977); their scores match.
-->

---
hideInToc: true
---

## Check yourself

**Why is Q4_0 4.5 bits per weight and not 4?**

- A. Every weight carries one extra sign bit
- B. GGUF adds padding between every single tensor
- C. The tokenizer is stored inside the weights
- D. Each block of 32 stores its scale

<Tips type="success" v-click>

**D.** 16 bytes of 4-bit numbers plus a 2-byte scale = 18 bytes per 32 weights. 18 × 8 ÷ 32 = 4.5 bits.

</Tips>
