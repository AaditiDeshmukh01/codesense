import os
import time
from dotenv import load_dotenv
from google.genai import errors
from supabase import create_client
from embedder import embed

load_dotenv(override=True)
db = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_SECRET_KEY"))

def embed_with_retry(texts):
    for attempt in range(5):
        try:
            return embed(texts)
        except errors.APIError as error:
            if error.code != 429 or attempt == 4:
                raise
            print("Rate limit reached, waiting 60 seconds...")
            time.sleep(60)

def save_chunks(repo, chunks):
    rows = []
    for i in range(0, len(chunks), 20):
        batch = chunks[i:i + 20]
        vectors = embed_with_retry(
            [f"title: {c['path']} | text: {c['content']}" for c in batch]
        )
        rows += [{**c, "repo": repo, "embedding": v} for c, v in zip(batch, vectors)]
        print(f"Embedded {len(rows)}/{len(chunks)}")

    db.table("chunks").delete().eq("repo", repo).execute()
    db.table("chunks").insert(rows).execute()
    return len(rows)
def count_chunks(repo):
    result = db.table("chunks").select("id", count="exact").eq("repo", repo).limit(1).execute()
    return result.count