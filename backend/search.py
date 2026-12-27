from store import db, embed_with_retry

def search(repo, question, count=5):
    vector = embed_with_retry([f"task: code retrieval | query: {question}"])[0]
    return db.rpc("match_chunks", {
        "query_embedding": vector,
        "repo_url": repo,
        "match_count": count,
    }).execute().data