<!-- Quantizes real 32-weight blocks from TinyTutor with llama.cpp's Q8_0 and Q4_0 rounding rules
     (quantize_row_q8_0_ref / quantize_row_q4_0_ref), skipping the 16-bit rounding of the scale. -->
<script setup lang="ts">
import { computed, ref } from 'vue'

// model.layers.0.self_attn.q_proj.weight in tinytutor-hf/model.safetensors, blocks 0, 37, 512, 206, 68, 1151
const blocks: { name: string; w: number[] }[] = [
  {
    name: 'Block 0',
    w: [
      0.0687, 0.0938, 0.0007, 0.038, -0.0279, -0.0023, 0.0251, 0.0099, 0.0538,
      -0.0184, -0.1006, 0.0311, 0.0476, -0.097, -0.0529, -0.0418, 0.0384,
      0.0424, 0.0448, 0.0123, -0.0557, 0.0497, 0.0357, 0.0242, -0.0861, -0.0003,
      -0.0314, -0.0661, -0.0195, -0.0587, 0.0759, -0.0149,
    ],
  },
  {
    name: 'Block 37',
    w: [
      -0.0786, 0.0077, 0.0556, 0.021, 0.0169, 0.0451, -0.0062, -0.0028, -0.0332,
      -0.0069, 0.0341, 0.0593, 0.0359, 0.0238, 0.0498, 0.0842, 0.0285, -0.0676,
      0.0223, 0.0475, 0.0514, 0.027, 0.0327, -0.0268, 0.0014, -0.0885, 0.1228,
      0.0066, 0.0078, 0.0099, 0.0051, -0.0566,
    ],
  },
  {
    name: 'Block 512',
    w: [
      0.1565, -0.0106, -0.0287, 0.1146, -0.0036, -0.0157, 0.0179, 0.0887,
      0.1398, 0.0603, -0.0594, -0.0093, 0.0862, -0.0075, -0.0905, 0.0304,
      0.0193, 0.0581, -0.0142, 0.0647, -0.0288, -0.0217, -0.0422, 0.0485,
      0.1121, 0.0037, 0.0362, 0.0231, -0.0005, 0.0451, -0.0561, 0.0542,
    ],
  },
  {
    name: 'Block 206 (even spread)',
    w: [
      -0.0678, -0.0115, 0.0113, 0.0565, -0.0061, -0.0619, 0.0707, 0.0057,
      -0.0364, 0.0595, 0.0269, 0.0499, 0.0329, -0.0709, 0.018, 0.0386, 0.0526,
      -0.0134, -0.03, -0.0469, 0.0669, -0.0315, 0.0603, -0.0692, -0.0245,
      -0.0435, 0.0579, -0.0419, -0.0317, -0.0517, -0.0483, 0.0094,
    ],
  },
  {
    name: 'Block 68 (one big weight)',
    w: [
      0.0009, 0.0059, -0.0146, -0.0091, -0.0147, -0.0915, -0.0323, 0.0175,
      -0.1395, 0.0031, 0.0107, -0.0091, -0.0066, -0.0034, 0.0035, 0.0536,
      0.0285, 0.0024, 0.0044, 0.0015, -0.0748, -0.022, 0.0294, -0.0658, -0.0479,
      -0.0715, -0.0275, 0.0075, -0.0037, 0.0302, 0.0355, 0.0089,
    ],
  },
  {
    name: 'Block 1151',
    w: [
      -0.0659, -0.0434, 0.0778, -0.003, -0.0636, -0.0259, 0.0017, 0.0373,
      -0.0837, -0.0394, 0.0547, 0.0306, 0.0031, 0.0488, 0.0526, -0.0242, 0.0021,
      0.0492, 0.0083, 0.0001, -0.0238, -0.0406, -0.0644, -0.0631, -0.0286,
      -0.0548, -0.0037, 0.0145, -0.0783, -0.0271, 0.1169, 0.039,
    ],
  },
]

function q8(x: number[]) {
  const amax = Math.max(...x.map(Math.abs))
  const d = amax / 127
  return x.map((v) => (d ? Math.round(v / d) * d : 0))
}
function q4(x: number[]) {
  let amax = 0
  let max = 0
  for (const v of x)
    if (Math.abs(v) > amax) {
      amax = Math.abs(v)
      max = v
    }
  const d = max / -8
  return x.map((v) => (d ? (Math.min(15, Math.floor(v / d + 8.5)) - 8) * d : 0))
}

const blockIndex = ref(0)
const format = ref<'q8' | 'q4'>('q8')
const weights = computed(() => blocks[blockIndex.value].w)
const restored = computed(() =>
  (format.value === 'q8' ? q8 : q4)(weights.value),
)
const zeroed = computed(
  () =>
    restored.value.filter((v, i) => v === 0 && weights.value[i] !== 0).length,
)

const W = 640,
  H = 200,
  mid = H / 2,
  scale = (mid - 12) / 0.16,
  step = 600 / 32
const cx = (i: number) => 20 + step * (i + 0.5)
</script>

<template>
  <div>
    <div class="flex flex-wrap items-center gap-4 mb-2 text-sm">
      <div class="flex gap-1" role="group" aria-label="Format">
        <button
          v-for="f in ['q8', 'q4'] as const"
          :key="f"
          class="px-3 py-1 rounded border border-gray-400/40"
          :class="
            format === f
              ? 'bg-blue-500/40'
              : 'bg-gray-400/10 hover:bg-gray-400/20'
          "
          :aria-pressed="format === f"
          @click="format = f"
        >
          {{ f === 'q8' ? 'Q8_0' : 'Q4_0' }}
        </button>
      </div>
      <label class="flex items-center gap-2">
        Block
        <select
          v-model.number="blockIndex"
          class="bg-white/70 dark:bg-black/40 border border-gray-400/40 rounded px-2 py-1"
        >
          <option v-for="(b, i) in blocks" :key="b.name" :value="i">
            {{ b.name }}
          </option>
        </select>
      </label>
    </div>
    <svg
      :viewBox="`0 0 ${W} ${H}`"
      class="w-full"
      role="img"
      aria-label="Trained weights as sticks, quantized values as dots"
    >
      <line
        x1="20"
        x2="620"
        :y1="mid"
        :y2="mid"
        stroke="currentColor"
        stroke-opacity="0.3"
      />
      <g v-for="(v, i) in weights" :key="i">
        <line
          :x1="cx(i)"
          :x2="cx(i)"
          :y1="mid"
          :y2="mid - v * scale"
          stroke="currentColor"
          stroke-opacity="0.35"
          stroke-width="3"
          stroke-linecap="round"
        />
        <circle
          :cx="cx(i)"
          :cy="mid - restored[i] * scale"
          r="4"
          :fill="restored[i] === 0 && v !== 0 ? '#f87171' : '#60a5fa'"
        />
      </g>
    </svg>
    <p class="text-sm opacity-80 !mt-1" aria-live="polite">
      {{ format === 'q8' ? 'Q8_0' : 'Q4_0' }}:
      <strong>{{ zeroed }} of 32</strong> weights rounded all the way to zero
      (red).
    </p>
  </div>
</template>
