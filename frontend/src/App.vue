<script setup>
import { ref, nextTick } from 'vue'
import { marked } from 'marked'
import DOMPurify from 'dompurify'

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
const ideas = ['Plan my day', 'Suggest a quick dinner', 'Draft a polite leave request']
const messages = ref([])
const input = ref('')
const loading = ref(false)
const error = ref('')
const list = ref(null)

const render = text => DOMPurify.sanitize(marked.parse(text, { breaks: true }))

async function scrollDown() {
  await nextTick()
  list.value.scrollTop = list.value.scrollHeight
}

function ask(idea) {
  input.value = idea
  send()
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
    if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Request failed. Try again.')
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
    <header>
      <span class="orb" :class="{ busy: loading }"></span>
      <h1>Jarvis</h1>
      <button v-if="messages.length" class="ghost" :disabled="loading" @click="messages = []">New chat</button>
    </header>

    <div ref="list" class="chat" aria-live="polite">
      <section v-if="!messages.length" class="empty">
        <span class="orb big"></span>
        <h2>How can I help today?</h2>
        <div class="ideas">
          <button v-for="idea in ideas" :key="idea" class="ghost" @click="ask(idea)">{{ idea }}</button>
        </div>
      </section>

      <template v-for="(m, i) in messages" :key="i">
        <div v-if="m.role === 'user'" class="msg user">{{ m.content }}</div>
        <div v-else class="msg assistant" v-html="render(m.content)"></div>
      </template>
      <p v-if="loading" class="thinking">Thinking…</p>
    </div>

    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <form @submit.prevent="send">
      <input v-model="input" maxlength="2000" placeholder="Ask me anything" aria-label="Message" />
      <button class="send" :disabled="loading || !input.trim()">Send</button>
    </form>
    <small>Don’t share private information.</small>
  </main>
</template>

<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;600&family=Sora:wght@600&display=swap');

:root {
  color-scheme: light dark;
  --bg: #f3f7f8;
  --surface: #fff;
  --ink: #0f2a33;
  --line: #d5e2e5;
  --accent: #0e7c86;
  --on-accent: #fff;
}

@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0c1b22;
    --surface: #142832;
    --ink: #e4f0f2;
    --line: #26434e;
    --accent: #3cc3cf;
    --on-accent: #062025;
  }
}

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font: 16px/1.55 Figtree, system-ui, sans-serif;
}

main {
  max-width: 720px;
  height: 100dvh;
  margin: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

header {
  display: flex;
  align-items: center;
  gap: 10px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--line);
}

h1,
h2 {
  font-family: Sora, system-ui, sans-serif;
  margin: 0;
}

h1 {
  font-size: 20px;
  flex: 1;
}

h2 {
  font-size: 26px;
}

.orb {
  width: 22px;
  height: 22px;
  flex: none;
  border-radius: 50%;
  border: 4px solid var(--accent);
  box-shadow: 0 0 12px var(--accent);
}

.orb.big {
  width: 72px;
  height: 72px;
  border-width: 10px;
}

.orb.busy {
  animation: pulse 1s ease-in-out infinite alternate;
}

@keyframes pulse {
  to {
    box-shadow: 0 0 2px var(--accent);
    transform: scale(.85);
  }
}

@media (prefers-reduced-motion: reduce) {
  .orb.busy {
    animation: none;
  }
}

.chat {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.empty {
  margin: auto;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 18px;
  text-align: center;
}

.ideas {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
}

.msg {
  max-width: 85%;
  padding: 10px 16px;
  border-radius: 18px;
  overflow-wrap: anywhere;
}

.user {
  align-self: flex-end;
  background: var(--accent);
  color: var(--on-accent);
  border-bottom-right-radius: 4px;
  white-space: pre-wrap;
}

.assistant {
  align-self: flex-start;
  background: var(--surface);
  border: 1px solid var(--line);
  border-bottom-left-radius: 4px;
}

.assistant> :first-child {
  margin-top: 0;
}

.assistant> :last-child {
  margin-bottom: 0;
}

.assistant pre {
  overflow-x: auto;
}

.thinking {
  margin: 0;
  opacity: .7;
}

form {
  display: flex;
  gap: 8px;
}

input,
button {
  font: inherit;
  color: inherit;
  border-radius: 999px;
}

input {
  flex: 1;
  min-width: 0;
  padding: 12px 18px;
  background: var(--surface);
  border: 1px solid var(--line);
}

button {
  cursor: pointer;
  padding: 8px 16px;
}

button:disabled {
  opacity: .5;
  cursor: default;
}

.ghost {
  background: transparent;
  border: 1px solid var(--line);
}

.ghost:hover:not(:disabled) {
  border-color: var(--accent);
}

.send {
  background: var(--accent);
  color: var(--on-accent);
  border: 0;
  font-weight: 600;
  padding-inline: 22px;
}

input:focus-visible,
button:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

small {
  text-align: center;
  opacity: .7;
}

.error {
  margin: 0;
  color: #d64545;
}
</style>