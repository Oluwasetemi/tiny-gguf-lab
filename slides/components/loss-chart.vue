<!-- TinyTutor's training and held-out validation loss from results.json, on a log scale.
     step: pass $clicks; 1 shows the random-guess line, 2 the steep drop, 3 the train/val gap at the end. -->
<script setup lang="ts">
defineProps<{ step?: number }>()

// [training step, train_loss, val_loss] from results.json of the included run
const log: [number, number, number][] = [
  [0, 6.6254, 6.5355],
  [50, 3.4528, 3.0927],
  [100, 0.2622, 0.1659],
  [150, 0.043, 0.0711],
  [200, 0.0331, 0.0391],
  [250, 0.0169, 0.0458],
  [300, 0.0303, 0.0152],
  [350, 0.0198, 0.0207],
  [400, 0.0121, 0.0087],
  [450, 0.0013, 0.0042],
  [500, 0.0011, 0.0041],
  [550, 0.0009, 0.0035],
  [600, 0.0007, 0.0031],
  [650, 0.0008, 0.0029],
  [700, 0.0006, 0.0029],
  [750, 0.0006, 0.0028],
  [800, 0.0007, 0.0028],
  [850, 0.0006, 0.0028],
  [899, 0.0007, 0.0028],
]
const W = 640,
  H = 270,
  L = 64,
  R = 20,
  T = 16,
  B = 40
const x = (s: number) => L + (s / 900) * (W - L - R)
const y = (v: number) => T + (1 - (Math.log10(v) + 4) / 5) * (H - T - B)
const trainPoints = log
  .map(([s, v]) => `${x(s).toFixed(1)},${y(v).toFixed(1)}`)
  .join(' ')
const valPoints = log
  .map(([s, , vv]) => `${x(s).toFixed(1)},${y(vv).toFixed(1)}`)
  .join(' ')
const grid = [10, 1, 0.1, 0.01, 0.001, 0.0001]
</script>

<template>
  <svg
    :viewBox="`0 0 ${W} ${H}`"
    class="w-full"
    role="img"
    aria-label="TinyTutor training loss falls from 6.63 to 0.0007 and validation loss falls from 6.54 to 0.0028 by step 899, on a log scale"
  >
    <g v-for="g in grid" :key="g">
      <line
        :x1="L"
        :x2="W - R"
        :y1="y(g)"
        :y2="y(g)"
        stroke="currentColor"
        stroke-opacity="0.12"
      />
      <text
        :x="L - 8"
        :y="y(g) + 4"
        text-anchor="end"
        class="tick"
        fill="currentColor"
        opacity="0.6"
      >
        {{ g }}
      </text>
    </g>
    <text
      v-for="s in [0, 300, 600]"
      :key="s"
      :x="x(s)"
      :y="H - 14"
      text-anchor="middle"
      class="tick"
      fill="currentColor"
      opacity="0.6"
    >
      {{ s }}
    </text>
    <text
      :x="x(900)"
      :y="H - 14"
      text-anchor="end"
      class="tick"
      fill="currentColor"
      opacity="0.6"
    >
      900 steps
    </text>

    <g :opacity="(step ?? 3) >= 1 ? 1 : 0" style="transition: opacity 400ms">
      <line
        :x1="L"
        :x2="W - R"
        :y1="y(6.5511)"
        :y2="y(6.5511)"
        stroke="#f59e0b"
        stroke-dasharray="5 5"
      />
      <text
        :x="W - R"
        :y="y(6.5511) + 16"
        text-anchor="end"
        class="note"
        fill="#f59e0b"
      >
        random guess over 700 tokens = ln(700) ≈ 6.55
      </text>
    </g>

    <polyline
      :points="valPoints"
      fill="none"
      stroke="#f87171"
      stroke-width="2.5"
      stroke-dasharray="6 4"
      stroke-linejoin="round"
    />
    <polyline
      :points="trainPoints"
      fill="none"
      stroke="#60a5fa"
      stroke-width="3"
      stroke-linejoin="round"
    />
    <circle :cx="x(0)" :cy="y(6.6254)" r="5" fill="#60a5fa" />
    <circle :cx="x(899)" :cy="y(0.0007)" r="5" fill="#60a5fa" />
    <circle :cx="x(899)" :cy="y(0.0028)" r="4.5" fill="#f87171" />

    <g :opacity="(step ?? 3) >= 2 ? 1 : 0" style="transition: opacity 400ms">
      <text :x="x(100) + 10" :y="y(0.2622) - 4" class="note" fill="#34d399">
        0.26 train / 0.17 val by step 100
      </text>
    </g>
    <g :opacity="(step ?? 3) >= 3 ? 1 : 0" style="transition: opacity 400ms">
      <text
        :x="x(899)"
        :y="y(0.0028) - 10"
        text-anchor="end"
        class="note"
        fill="#f87171"
      >
        val: 0.0028
      </text>
      <text
        :x="x(899)"
        :y="y(0.0007) + 22"
        text-anchor="end"
        class="note"
        fill="#60a5fa"
      >
        train: 0.0007
      </text>
    </g>
  </svg>
</template>

<style scoped>
svg text {
  font-family: inherit;
}
.tick {
  font-size: 12px;
}
.note {
  font-size: 14px;
}
</style>
