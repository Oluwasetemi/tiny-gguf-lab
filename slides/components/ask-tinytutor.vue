<!-- Streams an answer from a local llama-server, live on the slide.
     Works because llama-server allows cross-origin requests by default (--cors-origins *).
     Start the server first: llama-server -m tinytutor-q8_0.gguf --alias tinytutor -c 512 -np 1 --port 8080 -->
<script setup lang="ts">
import { ref } from 'vue'

const props = withDefaults(
  defineProps<{
    question?: string
    url?: string
    api?: 'openai' | 'anthropic'
    temperature?: number
    system?: string
    compact?: boolean
  }>(),
  {
    question: 'What is React?',
    url: 'http://localhost:8080',
    api: 'openai',
    temperature: 0,
  },
)

const q = ref(props.question)
const api = ref(props.api)
const answer = ref('')
const events = ref(0)
const status = ref<'idle' | 'streaming' | 'done' | 'error'>('idle')
const error = ref('')

async function ask() {
  answer.value = ''
  events.value = 0
  error.value = ''
  status.value = 'streaming'
  const anthropic = api.value === 'anthropic'
  // OpenAI takes the system prompt as a message; Anthropic takes it as a top-level field.
  const messages = [
    ...(props.system && !anthropic
      ? [{ role: 'system', content: props.system }]
      : []),
    { role: 'user', content: q.value },
  ]
  try {
    const res = await fetch(
      props.url + (anthropic ? '/v1/messages' : '/v1/chat/completions'),
      {
        method: 'POST',
        headers: {
          'content-type': 'application/json',
          ...(anthropic
            ? { 'x-api-key': 'local', 'anthropic-version': '2023-06-01' }
            : {}),
        },
        body: JSON.stringify({
          model: 'tinytutor',
          ...(props.system && anthropic ? { system: props.system } : {}),
          messages,
          max_tokens: 80,
          temperature: props.temperature,
          stream: true,
        }),
      },
    )
    if (!res.ok || !res.body)
      throw new Error(`${res.status} ${await res.text()}`)
    const handleLine = (raw: string) => {
      const line = raw.replace(/\r$/, '')
      if (!line.startsWith('data:')) return
      const payload = line.slice(5).trim()
      if (!payload || payload === '[DONE]') return
      const e = JSON.parse(payload)
      const piece = anthropic
        ? e.type === 'content_block_delta'
          ? e.delta?.text
          : undefined
        : e.choices?.[0]?.delta?.content
      if (piece) {
        answer.value += piece
        events.value++
      }
    }
    const reader = res.body.pipeThrough(new TextDecoderStream()).getReader()
    let buffer = ''
    while (true) {
      const { value, done } = await reader.read()
      if (done) break
      buffer += value
      const lines = buffer.split('\n')
      buffer = lines.pop() ?? ''
      for (const line of lines) handleLine(line)
    }
    if (buffer) handleLine(buffer)
    status.value = 'done'
  } catch (e) {
    status.value = 'error'
    error.value =
      e instanceof TypeError
        ? `No server at ${props.url}. Start llama-server in the project folder, then try again.`
        : String(e)
  }
}
</script>

<template>
  <div
    class="rounded-lg border border-gray-400/30 bg-gray-400/5 text-left"
    :class="compact ? 'p-3 text-sm' : 'p-4'"
  >
    <form class="flex flex-wrap gap-2 items-center" @submit.prevent="ask">
      <input
        v-model="q"
        aria-label="Question"
        class="flex-1 min-w-40 bg-white/70 dark:bg-black/40 border border-gray-400/40 rounded px-3 py-1.5"
      />
      <select
        v-model="api"
        aria-label="API format"
        class="bg-white/70 dark:bg-black/40 border border-gray-400/40 rounded px-2 py-1.5"
      >
        <option value="openai">OpenAI format</option>
        <option value="anthropic">Anthropic format</option>
      </select>
      <button
        type="submit"
        class="px-4 py-1.5 rounded bg-blue-500/40 hover:bg-blue-500/60"
        :disabled="status === 'streaming'"
      >
        {{ status === 'streaming' ? 'Streaming…' : 'Ask TinyTutor' }}
      </button>
    </form>
    <p class="text-xs opacity-60 !mt-2 font-mono break-all">
      POST {{ url
      }}{{ api === 'anthropic' ? '/v1/messages' : '/v1/chat/completions' }},
      temperature {{ temperature
      }}<span v-if="system">, with system prompt “{{ system }}”</span>
    </p>
    <p v-if="status === 'error'" class="text-red-400 !mt-2" role="alert">
      {{ error }}
    </p>
    <p
      v-else
      :class="compact ? '!mt-2 min-h-12' : 'text-lg !mt-2 min-h-8'"
      aria-live="polite"
    >
      {{ answer }}
    </p>
    <p v-if="status === 'done'" class="text-xs opacity-60 !mt-1">
      {{ events }} streamed pieces
    </p>
  </div>
</template>
