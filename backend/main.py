import os
import time
from collections import deque
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from google.genai import errors
from pydantic import BaseModel, Field
from answer import answer
from chunker import chunk_file
from loader import load_repo
from store import save_chunks, count_chunks

PUBLIC = os.getenv("PUBLIC_MODE") == "true"
ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
DEMOS = {
    "https://github.com/AaditiDeshmukh01/Aaditi-s-project",
    "https://github.com/pallets/itsdangerous",
    "https://github.com/pallets/markupsafe",
}
everyone = deque()
visitors = {}

app = FastAPI(title="CodeSense API")
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS,
                   allow_methods=["*"], allow_headers=["*"])

@app.exception_handler(errors.APIError)
def gemini_error(request, error):
    return JSONResponse(status_code=503,
                        content={"detail": "The AI service is busy. Try again in a minute."})

class RepoRequest(BaseModel):
    url: str = Field(max_length=200)

class AskRequest(RepoRequest):
    question: str = Field(min_length=3, max_length=300)

def check_repo(url):
    repo = url.rstrip("/")
    if PUBLIC and repo not in DEMOS:
        raise HTTPException(403, "This public demo supports only the demo repositories.")
    return repo

def drop_old(times, now):
    while times and now - times[0] > 60:
        times.popleft()

def check_limit(request):
    now = time.time()
    forwarded = request.headers.get("x-forwarded-for", "")
    ip = forwarded.split(",")[0].strip() or request.client.host
    drop_old(everyone, now)
    for key in list(visitors):
        drop_old(visitors[key], now)
        if not visitors[key]:
            del visitors[key]
    mine = visitors.get(ip, deque())
    if len(mine) >= 5:
        raise HTTPException(429, "You've asked 5 questions. Try again in a minute.")
    if len(everyone) >= 20:
        raise HTTPException(429, "The demo is busy. Try again in a minute.")
    mine.append(now)
    everyone.append(now)
    visitors[ip] = mine

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/index")
def index(request: RepoRequest):
    repo = check_repo(request.url)
    existing = count_chunks(repo)
    if existing:
        return {"repo": repo, "stored": existing}
    try:
        files = load_repo(repo)
    except ValueError as error:
        raise HTTPException(400, str(error))
    chunks = [c for f in files for c in chunk_file(f["path"], f["content"])]
    return {"repo": repo, "stored": save_chunks(repo, chunks)}

@app.post("/ask")
def ask(body: AskRequest, request: Request):
    repo = check_repo(body.url)
    check_limit(request)
    return answer(repo, body.question)