<!-- Shows text as TinyTutor's real tokens, with each token's id underneath.
     tokens: "piece:id" strings, e.g. ['▁What:278', '▁is:273']; prefix a piece with ! for a special token.
     shown: how many tokens to show (pass $clicks to reveal one per click); leave out to show all. -->
<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  tokens: string[]
  shown?: number
  ids?: boolean
  size?: string
}>()

const parsed = computed(() =>
  props.tokens.map((raw) => {
    const at = raw.lastIndexOf(':')
    let piece = raw.slice(0, at)
    const special = piece.startsWith('!')
    if (special) piece = piece.slice(1)
    return { piece, id: raw.slice(at + 1), special }
  }),
)
</script>

<template>
  <span
    class="toks"
    :style="{ fontSize: size ?? '1.1rem' }"
    :aria-label="`${parsed.length} tokens`"
  >
    <span
      v-for="(t, i) in parsed"
      :key="i"
      class="t"
      :class="{
        special: t.special,
        'hidden-token': shown !== undefined && i >= shown,
      }"
    >
      {{ t.piece }}
      <small v-if="ids !== false">{{ t.id }}</small>
    </span>
  </span>
</template>
