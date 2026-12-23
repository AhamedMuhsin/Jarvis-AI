from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Jarvis AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # we'll limit this to your site at deploy time
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/chat")
def chat(body: ChatRequest):
    return {"reply": f"You said: {body.message}"}  # AI comes in step 2