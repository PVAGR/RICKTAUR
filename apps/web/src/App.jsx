import { useMemo, useState } from "react";

const API_DEFAULT = import.meta.env.VITE_API_URL || "http://localhost:8000";

export function App() {
  const [apiUrl, setApiUrl] = useState(API_DEFAULT);
  const [userId, setUserId] = useState(localStorage.getItem("rick_user_id") || "rick");
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Rick Taur OS online. Ask for coding, repo summaries, or ops tasks.",
    },
  ]);
  const [health, setHealth] = useState("unknown");

  const canTalk = useMemo(
    () => typeof window !== "undefined" && ("webkitSpeechRecognition" in window || "SpeechRecognition" in window),
    [],
  );

  async function pingHealth() {
    try {
      const res = await fetch(`${apiUrl}/health`);
      const json = await res.json();
      setHealth(json.status || "down");
    } catch {
      setHealth("down");
    }
  }

  async function sendMessage() {
    const msg = text.trim();
    if (!msg || loading) return;
    setLoading(true);
    setMessages((prev) => [...prev, { role: "user", text: msg }]);
    setText("");
    try {
      localStorage.setItem("rick_user_id", userId);
      const res = await fetch(`${apiUrl}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_id: userId,
          session_id: "web-main",
          message: msg,
        }),
      });
      const json = await res.json();
      setMessages((prev) => [...prev, { role: "assistant", text: json.reply || "No response." }]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: `Request failed: ${err.message || "unknown error"}` },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function startVoiceInput() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) return;
    const rec = new SpeechRecognition();
    rec.lang = "en-US";
    rec.interimResults = false;
    rec.maxAlternatives = 1;
    rec.onresult = (event) => {
      const spoken = event.results?.[0]?.[0]?.transcript || "";
      setText(spoken);
    };
    rec.start();
  }

  return (
    <main className="shell">
      <section className="panel top">
        <h1>Rick Taur OS</h1>
        <p>Always-on digital twin dashboard</p>
        <div className="row">
          <label>
            API URL
            <input value={apiUrl} onChange={(e) => setApiUrl(e.target.value)} />
          </label>
          <label>
            User ID
            <input value={userId} onChange={(e) => setUserId(e.target.value)} />
          </label>
          <button onClick={pingHealth}>Health</button>
          <span className={`status ${health}`}>{health}</span>
        </div>
      </section>

      <section className="panel chat">
        <div className="messages">
          {messages.map((m, i) => (
            <article key={`${m.role}-${i}`} className={`msg ${m.role}`}>
              <strong>{m.role === "assistant" ? "OS" : "You"}</strong>
              <p>{m.text}</p>
            </article>
          ))}
        </div>
        <div className="composer">
          <input
            placeholder="Type a command. Example: /repo PVAGR/HeelKawn1"
            value={text}
            onChange={(e) => setText(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") sendMessage();
            }}
          />
          {canTalk ? <button onClick={startVoiceInput}>Voice</button> : null}
          <button onClick={sendMessage} disabled={loading}>
            {loading ? "Thinking..." : "Send"}
          </button>
        </div>
      </section>
    </main>
  );
}

