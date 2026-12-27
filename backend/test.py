from embedder import embed

query, login, maths = embed([
    "task: code retrieval | query: how is login checked?",
    "title: auth.py | text: def verify_password(user, password): ...",
    "title: math.py | text: def add(a, b): return a + b",
])

def score(a, b):
    return sum(x * y for x, y in zip(a, b))

print("size:", len(query))
print("login code:", score(query, login))
print("maths code:", score(query, maths))
