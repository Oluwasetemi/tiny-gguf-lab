<!-- Quantizes real 32-weight blocks from TinyTutor with llama.cpp's Q8_0 and Q4_0 rounding rules
     (quantize_row_q8_0_ref / quantize_row_q4_0_ref), skipping the 16-bit rounding of the scale. -->
<script setup lang="ts">
import { computed, ref } from 'vue'

// model.layers.0.self_attn.q_proj.weight in tinytutor-hf/model.safetensors, blocks 0, 37, 512, 733, 1136, 1151
const blocks: { name: string; w: number[] }[] = [
  {
    name: 'Block 0',
    w: [
      0.063007, 0.075806, 0.050534, 0.025993, 0.009651, 0.048978, -0.006101,
      -0.033304, -0.033107, 0.005275, 0.046639, -0.035262, 0.062133,
      -0.023575, -0.020272, 0.033852, 0.052579, 0.0081, -0.078542, -0.01256,
      -0.013838, 0.103779, 0.031882, -0.037843, -0.040418, -0.007314,
      -0.060755, 0.010622, -0.002718, 0.10297, 0.034873, -0.077041,
    ],
  },
  {
    name: 'Block 37',
    w: [
      0.018801, 0.041107, -0.021313, -0.016025, -0.104654, 0.054953,
      -0.005983, -0.034376, -0.050738, -0.024762, 0.063104, 0.037329,
      -0.009433, -0.03461, 0.000226, 0.035486, 0.099954, 0.045617, -0.012808,
      0.040607, 0.015881, -0.059986, 0.083555, 0.00773, 0.028132, -0.041721,
      0.024718, -0.044464, 0.004702, -0.023966, -0.044641, 0.052924,
    ],
  },
  {
    name: 'Block 512',
    w: [
      0.002296, -0.024174, 0.040504, -0.020823, -0.049654, 0.092423, 0.036416,
      0.050338, -0.065661, 0.040768, -0.023822, 0.033145, 0.005705, -0.049444,
      -0.023165, 0.091447, 0.036078, -0.036833, -0.003948, -0.013914,
      -0.112399, -0.014981, -0.079715, -0.019675, 0.051755, -0.001199,
      -0.010283, -0.086735, -0.026974, -0.051799, 0.072062, 0.105976,
    ],
  },
  {
    name: 'Block 733 (even spread)',
    w: [
      -0.020333, 0.060853, -0.013956, 0.029461, -0.054415, -0.021179,
      -0.035927, 0.041932, -0.024402, -0.031674, -0.048141, -0.056227,
      -0.052758, -0.042578, 0.046331, 0.004754, 0.061708, 0.019339, -0.01972,
      -0.021504, 0.018859, 0.025254, 0.007307, -0.053396, -0.044758, 0.035527,
      -0.025701, 0.025192, -0.016405, 0.033612, 0.011154, 0.045953,
    ],
  },
  {
    name: 'Block 1136 (one big weight)',
    w: [
      0.002194, -0.02738, 0.015783, -0.00758, 0.040824, 0.126273, -0.007069,
      0.042383, -0.015269, -0.010522, 0.001532, 0.022582, 0.082291, 0.057658,
      0.005129, -0.007556, 0.042385, -0.034172, -0.071013, 0.004794,
      -0.042435, 0.018514, 0.023069, -0.010548, 0.023895, 0.025276, 0.00764,
      -0.000836, -0.005192, -0.019299, 0.007481, 0.006251,
    ],
  },
  {
    name: 'Block 1151',
    w: [
      0.013718, -0.03036, -0.001597, 0.038599, -0.047043, -0.033768, 0.016536,
      0.03014, -0.033844, -0.048816, 0.115749, 0.021999, -0.003337, -0.044625,
      0.018048, -0.013933, 0.025956, 0.011166, 0.021314, 0.03127, -0.016558,
      0.033318, -0.060364, -0.020469, -0.025377, -0.072427, 0.063409,
      0.047897, -0.025042, 0.049544, 0.009541, -0.071349,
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
