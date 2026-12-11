"use client";

import { useState } from "react";

export default function Home() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState(null);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  async function ask(event) {
    event.preventDefault();
    const text = question.trim();
    if (!text) return;

    setBusy(true);
    setAnswer(null);
    setError(null);

    try {
      const response = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: text }),
      });
      const data = await response.json();

      if (!response.ok) {
        setError(data.error || `The server returned ${response.status}`);
      } else {
        setAnswer(data);
      }
    } catch (err) {
      // The request never arrived. Say so, rather than leaving it spinning.
      setError("Could not reach the backend. Is it running on port 8000?");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main>
      <h1>Onboarding assistant</h1>
      <p className="sub">
        Ask about this project. Answers come from its own documentation.
      </p>

      <form onSubmit={ask}>
        <label htmlFor="question" style={{ flex: "1 0 100%", fontSize: "0.85rem", color: "var(--soft)" }}>
          Your question
        </label>
        <input
          id="question"
          type="text"
          maxLength={500}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="How do I name my branch?"
        />
        <button type="submit" disabled={busy}>
          {busy ? "Thinking..." : "Ask"}
        </button>
      </form>

      {error && (
        <p className="answer error" role="status">
          {error}
        </p>
      )}

      {answer && (
        <div className="answer" role="status">
          {answer.answer}
        </div>
      )}

      {/*
        TICKET: the backend already sends back which documents the answer came
        from, in answer.sources. Nothing here displays them. Your job is to
        show them. Look at what /api/ask returns before you start.
      */}
    </main>
  );
}
