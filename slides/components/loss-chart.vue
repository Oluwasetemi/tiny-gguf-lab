<!-- TinyTutor's training loss from results.json, on a log scale.
     step: pass $clicks; 1 shows the random-guess line, 2 the steep drop, 3 the flat end. -->
<script setup lang="ts">
defineProps<{ step?: number }>()

// [training step, loss] from results.json of the included run
const log: [number, number][] = [
  [0, 6.5995],
  [50, 2.6971],
  [100, 0.157],
  [150, 0.0827],
  [200, 0.0426],
  [250, 0.0128],
  [300, 0.0104],
  [350, 0.002],
  [400, 0.0017],
  [450, 0.0025],
  [500, 0.0015],
  [550, 0.0009],
  [600, 0.0008],
  [650, 0.0007],
  [700, 0.0006],
  [750, 0.0006],
  [800, 0.0006],
  [850, 0.0006],
  [899, 0.0006],
]
const W = 640,
  H = 270,
  L = 64,
  R = 20,
  T = 16,
  B = 40
const x = (s: number) => L + (s / 900) * (W - L - R)
const y = (v: number) => T + (1 - (Math.log10(v) + 4) / 5) * (H - T - B)
const points = log
  .map(([s, v]) => `${x(s).toFixed(1)},${y(v).toFixed(1)}`)
  .join(' ')
const grid = [10, 1, 0.1, 0.01, 0.001, 0.0001]
</script>

<template>
  <svg
    :viewBox="`0 0 ${W} ${H}`"
    class="w-full"
    role="img"
    aria-label="TinyTutor training loss falls from 6.6 at step 0 to 0.0006 at step 899, on a log scale"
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
      :points="points"
      fill="none"
      stroke="#60a5fa"
      stroke-width="3"
      stroke-linejoin="round"
    />
    <circle :cx="x(0)" :cy="y(6.5995)" r="5" fill="#60a5fa" />
    <circle :cx="x(899)" :cy="y(0.0006)" r="5" fill="#60a5fa" />

    <g :opacity="(step ?? 3) >= 2 ? 1 : 0" style="transition: opacity 400ms">
      <text :x="x(100) + 10" :y="y(0.157) - 6" class="note" fill="#34d399">
        0.16 by step 100
      </text>
    </g>
    <g :opacity="(step ?? 3) >= 3 ? 1 : 0" style="transition: opacity 400ms">
      <text
        :x="x(899)"
        :y="y(0.0006) + 24"
        text-anchor="end"
        class="note"
        fill="#34d399"
      >
        0.0006 at step 899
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
