import React from "react";
import { Alert } from "../../components/ui.jsx";
import { admin } from "../../api/index.js";
import { useAction } from "../../hooks.js";

// Buttons shown follow the backend transition rules.
export default function ReviewActions({ report, assignments = [], onDone }) {
  const { busy, error, run } = useAction();
  const { id, status } = report;
  const canConfirm = status === "In Progress" && assignments.some((a) => a.status === "RESOLVED");

  const act = (fn, question, required) => {
    let comment = "";
    if (question) {
      comment = window.prompt(question);
      if (comment === null) return;
      if (required && !comment.trim()) return window.alert("A comment is required.");
    }
    run(async () => { await fn(id, comment); await onDone(); });
  };

  return (
    <>
      <Alert error={error} />
      <div className="actions">
        {status === "Verified" && <button className="btn" disabled={busy} onClick={() => act(admin.requestInfo, "What information is missing?", true)}>Request info</button>}
        {["Submitted", "Verified"].includes(status) && <button className="btn danger" disabled={busy} onClick={() => act(admin.reject, "Reason for rejection:", true)}>Reject</button>}
        {status === "Submitted" && <button className="btn primary" disabled={busy} onClick={() => act(admin.verify)}>Verify ›</button>}
        {canConfirm && <button className="btn success" disabled={busy} onClick={() => act(admin.confirm, "Confirmation comment (optional):")}>✓ Confirm resolution</button>}
        {!["Submitted", "Verified"].includes(status) && !canConfirm && <span className="muted">No action available at this stage.</span>}
      </div>
    </>
  );
}
