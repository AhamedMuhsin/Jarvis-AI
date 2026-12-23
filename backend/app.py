import logging
import os
from datetime import date
from typing import Literal

import openai
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

load_dotenv()

client = openai.OpenAI(
    api_key=os.environ["LLM_API_KEY"],
    base_url=os.environ["LLM_BASE_URL"],
)
MODEL = os.environ["LLM_MODEL"]

app = FastAPI(title="Jarvis AI")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # we'll limit this at deploy time
    allow_methods=["*"],
    allow_headers=["*"],
)


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=8000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    history: list[Message] = Field(default_factory=list, max_length=10)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/chat")
def chat(body: ChatRequest):
    system = (
        "You are Jarvis, a friendly daily-life assistant. "
        f"Keep answers short and practical. Today is {date.today()}."
    )
    messages = [{"role": "system", "content": system}]
    messages += [m.model_dump() for m in body.history]
    messages.append({"role": "user", "content": body.message})

    try:
        result = client.chat.completions.create(model=MODEL, messages=messages)
    except openai.RateLimitError:
        raise HTTPException(429, "Too many requests. Try again shortly.")
    except openai.APIError:
        logging.exception("AI provider error")
        raise HTTPException(502, "The AI service is unavailable.")

    return {"reply": result.choices[0].message.content}