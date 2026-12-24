# Jarvis AI

Jarvis AI is a web-based chat assistant for everyday questions and tasks. It has a Vue 3 frontend and a FastAPI backend that sends requests to an OpenAI-compatible language model provider.

## Live site

[Open Jarvis AI](https://ahamedmuhsin.github.io/Jarvis-AI/)

The site is hosted on GitHub Pages. The frontend is deployed from the `master` branch; the API backend must be hosted and configured separately.

## Features

- Chat with an AI assistant and start a new conversation.
- Use suggested prompts to get started.
- Keep recent messages as conversation context.
- Render assistant replies with Markdown.
- Check backend availability at `/api/health`.

## Tech stack

- **Frontend:** Vue 3, Vite, Marked, DOMPurify
- **Backend:** Python, FastAPI, Uvicorn
- **AI:** OpenAI-compatible chat completions API
- **Hosting:** GitHub Pages for the frontend; deploy the backend separately

## Run locally

### Prerequisites

- Python 3.10 or later
- Node.js 24 and npm
- An API key and API base URL for an OpenAI-compatible language model provider

### 1. Configure the backend

From the repository root, create a `.env` file and set the values provided by your AI provider:

```env
LLM_API_KEY=your_api_key
LLM_BASE_URL=https://your-provider-api-base-url
LLM_MODEL=your_model_name
ALLOWED_ORIGIN=http://localhost:5173
```

Keep the API key private. The `.env` file is ignored by Git and should never be committed.

Create and activate a virtual environment, then install the backend dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
```

Start the API from the repository root:

```powershell
python -m uvicorn backend.app:app --reload
```

The API runs at `http://127.0.0.1:8000`. Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

### 2. Start the frontend

In a second terminal, from the repository root:

```powershell
cd frontend
npm install
npm run dev
```

Open the local address printed by Vite (by default, `http://localhost:5173`). The frontend uses `http://127.0.0.1:8000` as its default API URL. To use a different backend, set `VITE_API_URL` when starting or building the frontend.

## Deployment

The GitHub Actions workflow builds and publishes the frontend to GitHub Pages when changes are pushed to `master`. It reads the repository Actions variable `VITE_API_URL` at build time. Set this variable to the public base URL of your deployed backend; the frontend calls its `/api/chat` endpoint.

For the deployed backend, set `LLM_API_KEY`, `LLM_BASE_URL`, and `LLM_MODEL` in the backend host's environment. Set `ALLOWED_ORIGIN` to the live frontend origin:

```text
https://ahamedmuhsin.github.io
```

The backend is not deployed by the frontend workflow. The live chat will need a reachable backend and valid provider configuration.

## Project layout

```text
backend/
  app.py              FastAPI application and chat API
  requirements.txt    Python dependencies
frontend/
  src/                Vue application
  package.json        Frontend scripts and dependencies
.github/workflows/
  deploy.yml          GitHub Pages deployment workflow
```
