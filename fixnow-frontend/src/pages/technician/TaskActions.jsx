import React from "react";
import { Alert } from "../../components/ui.jsx";
import { tech } from "../../api/index.js";
import { useAction } from "../../hooks.js";

export default function TaskActions({ task, onDone }) {
  const { busy, error, run } = useAction();
  const act = (status, question) => {
    let comment = "";
    if (question) {
      comment = window.prompt(question);
      if (comment === null) return;
      if (!comment.trim()) return window.alert("A comment is required.");
    }
    run(async () => { await tech.status(task.id, status, comment); await onDone(); });
  };
  const s = task.status;
  return (
    <>
      <Alert error={error} />
      <div className="actions">
        {s === "ASSIGNED" && <button className="btn danger" disabled={busy} onClick={() => act("DECLINED", "Why do you decline this task?")}>Decline</button>}
        {s === "ASSIGNED" && <button className="btn primary" disabled={busy} onClick={() => act("ACCEPTED")}>Accept</button>}
        {["ACCEPTED", "IN_PROGRESS"].includes(s) && <button className="btn" disabled={busy} onClick={() => act("BLOCKED", "Describe the blocker:")}>Report blocker</button>}
        {["ACCEPTED", "BLOCKED"].includes(s) && <button className="btn primary" disabled={busy} onClick={() => act("IN_PROGRESS")}>{s === "BLOCKED" ? "Resume work" : "Start work"}</button>}
        {s === "IN_PROGRESS" && <button className="btn success" disabled={busy} onClick={() => act("RESOLVED")}>✓ Mark resolved</button>}
      </div>
    </>
  );
}
