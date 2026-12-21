<!-- Quantizes real 32-weight blocks from TinyTutor with llama.cpp's Q8_0 and Q4_0 rounding rules
     (quantize_row_q8_0_ref / quantize_row_q4_0_ref), skipping the 16-bit rounding of the scale. -->
<script setup lang="ts">
import { computed, ref } from 'vue'

// model.layers.0.self_attn.q_proj.weight in tinytutor-hf/model.safetensors, blocks 0, 37, 512, 206, 68, 1151
const blocks: { name: string; w: number[] }[] = [
  {
    name: 'Block 0',
    w: [
      0.068729, 0.093806, 0.000704, 0.038027, -0.027924, -0.002339, 0.025146,
      0.009947, 0.053839, -0.018389, -0.10061, 0.031116, 0.047591, -0.097011,
      -0.052911, -0.041821, 0.038385, 0.042357, 0.044781, 0.012303, -0.05568,
      0.049723, 0.03571, 0.024214, -0.086138, -0.000322, -0.031386, -0.066108,
      -0.019456, -0.058665, 0.075905, -0.014927,
    ],
  },
  {
    name: 'Block 37',
    w: [
      -0.078578, 0.00766, 0.055552, 0.021012, 0.016937, 0.045068, -0.00624,
      -0.002837, -0.033228, -0.006876, 0.034121, 0.059264, 0.035887, 0.023829,
      0.049767, 0.0842, 0.028526, -0.067566, 0.022302, 0.047527, 0.051375,
      0.02701, 0.032693, -0.026801, 0.001361, -0.088484, 0.122814, 0.006607,
      0.007845, 0.009869, 0.005121, -0.056624,
    ],
  },
  {
    name: 'Block 512',
    w: [
      0.156481, -0.010561, -0.028684, 0.114607, -0.003568, -0.015723, 0.017909,
      0.088717, 0.139849, 0.060298, -0.059446, -0.009281, 0.086203, -0.007522,
      -0.090548, 0.03035, 0.019325, 0.058111, -0.014178, 0.064684, -0.028778,
      -0.021702, -0.042155, 0.048487, 0.112054, 0.00365, 0.036211, 0.02307,
      -0.000495, 0.045085, -0.056084, 0.054203,
    ],
  },
  {
    name: 'Block 206 (even spread)',
    w: [
      -0.067784, -0.011487, 0.01127, 0.056495, -0.006076, -0.061877, 0.070706,
      0.005731, -0.036422, 0.059461, 0.026905, 0.04987, 0.032947, -0.070903,
      0.01803, 0.038622, 0.052588, -0.013401, -0.029966, -0.046932, 0.066859,
      -0.031544, 0.060317, -0.069159, -0.024457, -0.043482, 0.057936, -0.04188,
      -0.031714, -0.051668, -0.048304, 0.00938,
    ],
  },
  {
    name: 'Block 68 (one big weight)',
    w: [
      0.000855, 0.005854, -0.014631, -0.009067, -0.014707, -0.091528, -0.032309,
      0.017501, -0.139461, 0.003074, 0.010693, -0.009098, -0.006551, -0.003353,
      0.003547, 0.05356, 0.028474, 0.002429, 0.004352, 0.001509, -0.074778,
      -0.021977, 0.029381, -0.06576, -0.047877, -0.071518, -0.027457, 0.007506,
      -0.003678, 0.030183, 0.035508, 0.008939,
    ],
  },
  {
    name: 'Block 1151',
    w: [
      -0.065938, -0.043409, 0.077798, -0.002976, -0.063579, -0.025939, 0.001731,
      0.037252, -0.083672, -0.039358, 0.054709, 0.030571, 0.003138, 0.04884,
      0.052624, -0.024245, 0.002066, 0.049189, 0.008344, 6.6e-5, -0.023762,
      -0.040562, -0.064426, -0.063099, -0.028614, -0.054829, -0.003722,
      0.014524, -0.078309, -0.027079, 0.116866, 0.038998,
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
