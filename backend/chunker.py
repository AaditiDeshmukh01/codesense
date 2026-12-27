import ast

MAX_LINES = 60
OVERLAP = 10
DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
def find_starts(code: str):
    starts = {0}
    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError):
        return [0]
    for node in ast.walk(tree):
        if isinstance(node, DEFS):
            first = min([node.lineno] + [d.lineno for d in node.decorator_list])
            starts.add(first - 1)
    merged = [0]
    for start in sorted(starts):
        if start - merged[-1] >= 5:
            merged.append(start)
    return merged

  

def chunk_file(path: str, content: str):
    lines = content.splitlines()
    starts = find_starts(content) if path.endswith(".py") else [0]
    chunks = []
    for begin, end in zip(starts, starts[1:] + [len(lines)]):
        i = begin
        while i < end:
            stop = min(i + MAX_LINES, end)
            text = "\n".join(lines[i:stop])
            if text.strip():
                chunks.append({"path": path, "start_line": i + 1,
                               "end_line": stop, "content": text})
            if stop == end:
                break
            i = stop - OVERLAP
    return chunks