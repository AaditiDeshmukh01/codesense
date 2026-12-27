from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from loader import load_repo
from chunker import chunk_file
from store import save_chunks
from store import save_chunks
from search import search
from answer import answer
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from google.genai import errors
from store import save_chunks, count_chunks
from store import save_chunks, count_chunks

app = FastAPI(title="CodeSense API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.exception_handler(errors.APIError)
def gemini_error(request, error):
    return JSONResponse(
        status_code=503,
        content={"detail": "The AI service is busy or unavailable. Try again in a minute."},
    )

class RepoRequest(BaseModel):
    url: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/load")
def load(request: RepoRequest):
    try:
        files = load_repo(request.url)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    chunks = [c for f in files for c in chunk_file(f["path"], f["content"])]
    return {"files": len(files), "chunks": len(chunks), "sample": chunks[:3]}
@app.post("/index")
def index(request: RepoRequest):
    repo = request.url.rstrip("/")
    existing = count_chunks(repo)
    if existing:
        return {"repo": repo, "stored": existing}
    try:
        files = load_repo(repo)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    chunks = [c for f in files for c in chunk_file(f["path"], f["content"])]
    return {"repo": repo, "stored": save_chunks(repo, chunks)}
class SearchRequest(RepoRequest):
    question: str

@app.post("/search")
def search_code(request: SearchRequest):
    return search(request.url.rstrip("/"), request.question)
@app.post("/ask")
def ask(request: SearchRequest):
    return answer(request.url.rstrip("/"), request.question)