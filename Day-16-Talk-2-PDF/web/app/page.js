"use client";
import { useEffect, useRef, useState } from "react";
import Markdown from "react-markdown";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function call(path, options) {
  const res = await fetch(API + path, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Request failed.");
  return data;
}

// fetch cannot report upload progress, so the upload uses XMLHttpRequest.
function send(file, onProgress) {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", API + "/upload");
    xhr.responseType = "json";
    xhr.upload.onprogress = (e) => e.lengthComputable && onProgress(Math.round((e.loaded / e.total) * 100));
    xhr.onload = () => {
      if (xhr.status === 200) return resolve(xhr.response);
      const detail = xhr.response?.detail;
      reject(new Error(typeof detail === "string" ? detail : "Upload failed."));
    };
    xhr.onerror = () => reject(new Error("Cannot reach the server. Is the backend running?"));
    const body = new FormData();
    body.append("file", file);
    xhr.send(body);
  });
}

function Progress({ name, percent }) {
  const [seconds, setSeconds] = useState(0);
  useEffect(() => {
    const timer = setInterval(() => setSeconds((s) => s + 1), 1000);
    return () => clearInterval(timer);
  }, []);
  const sent = percent >= 100;
  return (
    <div className="progress" role="status">
      <b>{name}</b>
      <div className={sent ? "track working" : "track"}>
        <span style={{ width: sent ? "100%" : `${percent}%` }} />
      </div>
      <small>{sent ? "Reading and indexing your PDF" : `Uploading ${percent}%`} ({seconds}s)</small>
    </div>
  );
}

const PROMPTS = ["Summarize this document", "List the key points", "What dates and amounts are mentioned?"];

// Reveals an answer gradually; long answers type faster so none takes more than a few seconds.
function Typed({ text, follow, onDone }) {
  const [length, setLength] = useState(0);
  useEffect(() => {
    const instant = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const step = instant ? text.length : Math.max(2, Math.ceil(text.length / 250));
    let shown = 0;
    const timer = setInterval(() => {
      shown += step;
      setLength(shown);
      follow.current?.scrollIntoView({ block: "nearest" });
      if (shown >= text.length) {
        clearInterval(timer);
        onDone();
      }
    }, 16);
    return () => clearInterval(timer);
  }, [text]);
  return <Markdown>{text.slice(0, length) + (length < text.length ? " ▍" : "")}</Markdown>;
}

export default function Home() {
  const [doc, setDoc] = useState(null);
  const [messages, setMessages] = useState([]);
  const [sources, setSources] = useState([]);
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [file, setFile] = useState(null);
  const [percent, setPercent] = useState(0);
  const [dragging, setDragging] = useState(false);
  const [online, setOnline] = useState(null);
  const end = useRef(null);
  const [theme, setTheme] = useState("dark");

  useEffect(() => {
    let saved = "dark";
    try { saved = localStorage.getItem("theme") || "dark"; } catch {}
    setTheme(saved);
    document.documentElement.dataset.theme = saved;
  }, []);

  function toggleTheme() {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem("theme", next); } catch {}
  }

  useEffect(() => {
    const check = () => fetch(API + "/openapi.json").then((r) => setOnline(r.ok), () => setOnline(false));
    check();
    const timer = setInterval(check, 15000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    end.current?.scrollIntoView({ block: "nearest" });
  }, [messages, busy]);

  async function upload(file) {
    if (!file || busy) return;
    setBusy("upload"); setError(""); setFile(file.name); setPercent(0);
    try {
      const data = await send(file, setPercent);
      setDoc({ ...data, name: file.name });
      setMessages([]); setSources([]);
    } catch (e) { setError(e.message); }
    setBusy("");
  }

  async function ask(e, preset) {
    e?.preventDefault();
    const q = (preset ?? question).trim();
    if (!q || busy) return;
    setQuestion(""); setBusy("Searching the document"); setError("");
    setMessages((m) => [...m, { role: "you", text: q }]);
    try {
      const data = await call("/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: doc.session_id, question: q }),
      });
      setMessages((m) => [...m, { role: "agent", text: data.answer, sources: data.sources, typing: true }]);
      setSources(data.sources);
    } catch (e) { setError(e.message); setQuestion(q); }
    setBusy("");
  }

  const picker = (label) => (
    <label className="button">
      {label}
      <input type="file" accept="application/pdf" onChange={(e) => { upload(e.target.files[0]); e.target.value = ""; }} />
    </label>
  );

  return (
    <div className="shell">
      <nav>
        <div className="brand"><i className="logo">T2</i><strong>Talk 2 PDF</strong></div>
        {picker(doc ? "New document" : "Upload PDF")}
        {doc && (
          <div className="doc">
            <b>{doc.name}</b>
            <small>{doc.pages} {doc.pages === 1 ? "page" : "pages"}, {doc.chunks} passages indexed</small>
          </div>
        )}
        <div className="credit"><i className="logo">RY</i><span><small>Developed by</small><b>Rajarshi Yadav</b></span></div>
      </nav>
      <header>
        <span className="title">{doc ? doc.name : "New chat"}</span>
<div className="actions">
        <span className={`status ${online ? "on" : online === false ? "off" : ""}`}>
          {online ? "Online" : online === false ? "Server offline" : "Connecting"}
        </span>
          <button className="theme" onClick={toggleTheme}
            aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}>
            {theme === "dark" ? "☀️ Light" : "🌙 Dark"}
          </button>
        </div>
      </header>
      <main className={dragging ? "dragging" : ""}
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={(e) => !e.currentTarget.contains(e.relatedTarget) && setDragging(false)}
        onDrop={(e) => { e.preventDefault(); setDragging(false); upload(e.dataTransfer.files[0]); }}>
        <section className="chat">
          <div className="thread" aria-live="polite">
            {!doc && busy !== "upload" && (
              <div className="empty">
                <h1>Ask your document anything.</h1>
                <p className="byline">Developed by <b>Rajarshi Yadav</b></p>
                <p>Drop a PDF here. Answers come with the passages they are based on.</p>
                {picker("Choose PDF")}
              </div>
            )}
            {doc && messages.length === 0 && (
              <div className="empty">
                <h1>What would you like to know?</h1>
                <div className="chips">
                  {PROMPTS.map((p) => <button key={p} disabled={!!busy} onClick={() => ask(null, p)}>{p}</button>)}
                </div>
              </div>
            )}
            {messages.map((m, i) => (
              <article key={i} className={m.role}>
                {m.typing ? (
                  <Typed text={m.text} follow={end}
                    onDone={() => setMessages((all) => all.map((x, j) => (j === i ? { ...x, typing: false } : x)))} />
                ) : (
                  <Markdown>{m.text}</Markdown>
                )}
                {!m.typing && m.sources?.length > 0 && (
                  <button className="cite" onClick={() => setSources(m.sources)}>
                    Show sources: page {[...new Set(m.sources.map((s) => s.page))].join(", ")}
                  </button>
                )}
              </article>
            ))}
            {busy === "upload" && <Progress name={file} percent={percent} />}
            {busy && busy !== "upload" && <p className="typing" role="status"><i /><i /><i />{busy}</p>}
            {error && <p className="error" role="alert">{error}</p>}
            <div ref={end} />
          </div>
          <form onSubmit={ask}>
            <input aria-label="Question" value={question} onChange={(e) => setQuestion(e.target.value)}
              placeholder={doc ? "Ask a question about this PDF" : "Upload a PDF first"} disabled={!doc} />
            <button className="button" disabled={!doc || !!busy}>Ask</button>
          </form>
        </section>
        <aside>
          <h2>Sources</h2>
          {sources.length === 0 && <p>Passages used in an answer appear here.</p>}
          {sources.map((s, i) => (
            <blockquote key={i}><b>Page {s.page}</b>{s.text}</blockquote>
          ))}
        </aside>
      </main>
    </div>
  );
}