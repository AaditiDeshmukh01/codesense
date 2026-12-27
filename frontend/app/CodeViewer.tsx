"use client";
import { useEffect, useRef } from "react";
import { Highlight, themes } from "prism-react-renderer";

export type Source = { path: string; start_line: number; end_line: number; content: string; similarity: number };
export type Selection = { source: Source; start: number; end: number };

export default function CodeViewer({ selection, repo, onClose }: { selection: Selection; repo: string; onClose: () => void }) {
  const { source, start, end } = selection;
  const box = useRef<HTMLElement>(null);
  useEffect(() => {
    box.current?.querySelector(".hit")?.scrollIntoView({ block: "nearest" });
  }, [selection]);
  const ext = source.path.split(".").pop() ?? "";
  const language = ({ py: "python", md: "markdown", ts: "tsx", js: "jsx" } as Record<string, string>)[ext] ?? ext;

  return (
    <aside ref={box} className="viewer">
      <div className="viewer-head">
        <strong>{source.path}</strong>
        <a href={`${repo}/blob/HEAD/${source.path}?plain=1#L${start}-L${end}`} target="_blank" rel="noreferrer">Open in GitHub</a>
        <button type="button" onClick={onClose}>Close</button>
      </div>
      <Highlight theme={themes.github} code={source.content} language={language}>
        {({ tokens, getLineProps, getTokenProps }) => (
          <pre>
            {tokens.map((line, i) => {
              const number = source.start_line + i;
              const hit = number >= start && number <= end;
              return (
                <div key={number} {...getLineProps({ line, className: hit ? "hit" : "" })}>
                  <span className="num">{number}</span>
                  {line.map((token, k) => <span key={k} {...getTokenProps({ token })} />)}
                </div>
              );
            })}
          </pre>
        )}
      </Highlight>
    </aside>
  );
}