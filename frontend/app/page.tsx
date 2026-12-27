"use client";
import { FormEvent, useState } from "react";
import Markdown from "react-markdown";
import CodeViewer, { Source, Selection } from "./CodeViewer";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8001";
const EXAMPLES = ["What does this project do?", "How is a signature verified?", "Where are errors defined?"];
type Result = { answer: string; sources: Source[] };
const DEMOS = [
  { name: "My Expense Tracker", url: "https://github.com/AaditiDeshmukh01/Aaditi-s-project",
    questions: ["How does user login work?", "Where are transactions added?", "How are budgets shown?"] },
  { name: "ItsDangerous ", url: "https://github.com/pallets/itsdangerous",
    questions: EXAMPLES },
      { name: "MarkupSafe ", url: "https://github.com/pallets/markupsafe",
    questions: ["What does this project do?", "How is text escaped?", "What is the Markup class?"] },
];

async function post(path: string, body: object) {
  const res = await fetch(API + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  }).catch(() => { throw new Error("Can't reach the server. Check that the backend is running."); });
  if (!res.ok) {
    const data = await res.json().catch(() => null);
    throw new Error(typeof data?.detail === "string" ? data.detail : "Something went wrong. Check the backend terminal.");
  }
  return res.json();
}

export default function Home() {
  const [url, setUrl] = useState("");
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState<"prepare" | "ask" | null>(null);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [result, setResult] = useState<Result | null>(null);
  const [selected, setSelected] = useState<Selection | null>(null);
  const repo = url.trim().replace(/\/+$/, "");

  async function run(kind: "prepare" | "ask", e: FormEvent) {
    e.preventDefault();
    setSelected(null);
    setBusy(kind); setError(""); setNotice("");
    if (kind === "ask") setResult(null);
    try {
      if (kind === "prepare") {
        const data = await post("/index", { url: repo });
        setNotice(`Ready. ${data.stored} code sections saved.`);
      } else {
        setResult(await post("/ask", { url: repo, question }));
      }
    } catch (err) {
      setError((err as Error).message);
    }
    setBusy(null);
  }

  function open(cite: string) {
    const match = cite.match(/^(.*):(\d+)(?:-(\d+))?$/);
    if (!match || !result) return;
    const path = match[1], start = Number(match[2]), end = Number(match[3] ?? match[2]);
    const source = result.sources.find((s) => s.path === path && s.start_line <= start && s.end_line >= end);
    if (source) { setError(""); setSelected({ source, start, end }); }
    else setError("That citation isn't in the retrieved code, so don't rely on it.");
  }

  const linked = result?.answer.replace(
    /\[((?:[^\[\]\n,:]+:\d+(?:-\d+)?)(?:,\s*[^\[\]\n,:]+:\d+(?:-\d+)?)*)\]/g,
    (_, group: string) =>
      group.split(/,\s*/).map((c) => `[\`${c}\`](#${encodeURIComponent(c)})`).join(", ")
  ) ?? "";

  return (
    <main>
      <h1>CodeSense</h1>
      <p className="lead">Ask questions about any public GitHub project and see the exact lines behind each answer.</p>

      <p className="hint">No link handy? Try a demo:</p>
      <div className="chips">
        {DEMOS.map((d) => (
          <button type="button" key={d.url} disabled={busy !== null}
            onClick={() => { setUrl(d.url); setQuestion(""); setResult(null); setSelected(null); setNotice(""); setError(""); }}>
            {d.name}
          </button>
        ))}
      </div>
      <br />
      <form onSubmit={(e) => run("prepare", e)}>
    
        <label htmlFor="url">1. Paste a GitHub repository link</label>
        <div className="row">
          <input id="url" type="url" required value={url} placeholder="https://github.com/owner/project"
            disabled={busy !== null}
            onChange={(e) => { setUrl(e.target.value); setResult(null); setSelected(null); setNotice(""); setError(""); }} />
          <button disabled={busy !== null}>{busy === "prepare" ? "Preparing…" : "Prepare repository"}</button>
        </div>
        <p className="hint">Needed once per project. It can take a few minutes. Already prepared? Go to step 2.</p>
      </form>

      <form onSubmit={(e) => run("ask", e)}>
        <label htmlFor="q">2. Ask a question</label>
        <div className="row">
          <input id="q" required value={question} placeholder="How does login work?"
            onChange={(e) => setQuestion(e.target.value)} />
          <button disabled={busy !== null || !repo}>{busy === "ask" ? "Reading code…" : "Ask"}</button>
        </div>
                <div className="chips">
          {(DEMOS.find((d) => d.url === repo)?.questions ?? EXAMPLES).map((q) => (
            <button type="button" key={q} onClick={() => setQuestion(q)}>{q}</button>
          ))}
        </div>
      </form>

      <div aria-live="polite">
        {busy && <p className="status">{busy === "prepare" ? "Reading and saving the code. Keep this tab open." : "Finding the right code and writing your answer."}</p>}
        {notice && <p className="status ok">{notice}</p>}
        {error && <p className="status bad">{error}</p>}
      </div>

      {result && (
        <div className={selected ? "split" : ""}>
          <section>
            <h2>Answer</h2>
            <Markdown components={{
              a: ({ href, children }) => href?.startsWith("#")
                ? <button type="button" className="cite" onClick={() => open(decodeURIComponent(href.slice(1)))}>{children}</button>
                : <a href={href}>{children}</a>,
            }}>{linked}</Markdown>

            {result.sources.length > 0 && (
              <details>
                <summary>View retrieved chunks ({result.sources.length})</summary>
                <ol className="sources">
                  {result.sources.map((s) => {
                    const cite = `${s.path}:${s.start_line}-${s.end_line}`;
                    return (
                      <li key={cite}>
                        <button type="button" className="cite" onClick={() => open(cite)}>{cite}</button>
                        <span className="score">similarity {s.similarity.toFixed(3)}</span>
                        <pre>{s.content}</pre>
                      </li>
                    );
                  })}
                </ol>
              </details>
            )}
          </section>
          {selected && <CodeViewer selection={selected} repo={repo} onClose={() => setSelected(null)} />}
        </div>
      )}
    </main>
  );
}