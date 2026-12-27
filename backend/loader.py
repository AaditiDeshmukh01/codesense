import re
import subprocess
import tempfile
from pathlib import Path

ALLOWED = {".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".md"}
SKIP = {".git", "node_modules", ".venv", "dist", "build", "__pycache__",
        "tests", "test", "docs", ".github"}
MAX_BYTES = 100_000

def load_repo(url: str):
    if not re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+/?", url):
        raise ValueError("Enter a valid GitHub repo URL")

    with tempfile.TemporaryDirectory() as tmp:
        result = subprocess.run(
            ["git", "clone", "--depth", "1", url, tmp],
            capture_output=True, timeout=60,
        )
        if result.returncode != 0:
            raise ValueError("Could not clone. Is the repo public?")

        files = []
        for path in Path(tmp).rglob("*"):
            rel = path.relative_to(tmp)
            if path.is_symlink() or not path.is_file():
                continue
            if SKIP & set(rel.parts) or path.suffix not in ALLOWED:
                continue
            if path.stat().st_size > MAX_BYTES:
                continue
            files.append({"path": str(rel), "content": path.read_text(errors="ignore")})
        return files