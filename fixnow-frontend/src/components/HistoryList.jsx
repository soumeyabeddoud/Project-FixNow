import React from "react";
import { formatDateTime } from "../constants.js";

export default function HistoryList({ items }) {
  return (
    <div className="card">
      <h3>History</h3>
      <ul className="history">
        {items.map((h) => (
          <li key={h.id}>
            <strong>{h.old_status ? `${h.old_status} → ${h.new_status}` : h.new_status}</strong>
            <small>{formatDateTime(h.created_at)} · {h.changed_by_name || h.changed_by_email}</small>
            {h.comment && <p>{h.comment}</p>}
          </li>
        ))}
        {!items.length && <li className="muted">No history.</li>}
      </ul>
    </div>
  );
}
