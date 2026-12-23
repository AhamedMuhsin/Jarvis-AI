<script setup>
import { ref, nextTick } from 'vue'

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
const messages = ref([])
const input = ref('')
const loading = ref(false)
const error = ref('')
const list = ref(null)

async function scrollDown() {
  await nextTick()
  list.value.scrollTop = list.value.scrollHeight
}

async function send() {
  const text = input.value.trim()
  if (!text || loading.value) return

  const history = messages.value
    .slice(-10)
    .map(m => ({ role: m.role, content: m.content.slice(0, 8000) }))

  messages.value.push({ role: 'user', content: text })
  input.value = ''
  error.value = ''
  loading.value = true
  scrollDown()

  try {
    const res = await fetch(`${API}/api/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text, history }),
    })
    const data = await res.json()
    if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Request failed')
    messages.value.push({ role: 'assistant', content: data.reply })
  } catch (e) {
    messages.value.pop()
    input.value = text
    error.value = e.message
  } finally {
    loading.value = false
    scrollDown()
  }
}
</script>

<template>
  <main>
    <h1>Jarvis AI</h1>
    <div ref="list" class="chat">
      <p v-for="(m, i) in messages" :key="i" :class="m.role">{{ m.content }}</p>
      <p v-if="loading">Thinking…</p>
    </div>
    <p v-if="error" class="error">{{ error }}</p>
    <form @submit.prevent="send">
      <input v-model="input" maxlength="2000" placeholder="Ask me anything" />
      <button :disabled="loading">Send</button>
    </form>
    <small>Don’t share private information.</small>
  </main>
</template>

<style>
body {
  margin: 0;
  font-family: system-ui, sans-serif;
}

main {
  max-width: 640px;
  margin: auto;
  padding: 16px;
  height: 100dvh;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
}

.chat {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.chat p {
  padding: 10px 14px;
  border-radius: 12px;
  white-space: pre-wrap;
}

.user {
  align-self: flex-end;
  background: #2563eb;
  color: white;
}

.assistant {
  align-self: flex-start;
  background: #eee;
  color: #111;
}

form {
  display: flex;
  gap: 8px;
}

input {
  flex: 1;
  padding: 10px;
}

.error {
  color: #c00;
}
</style>