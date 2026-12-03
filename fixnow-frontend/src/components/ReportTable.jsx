import React from "react";
import { Badge } from "./ui.jsx";
import { CATEGORIES, formatDate, reportRef } from "../constants.js";

export default function ReportTable({ reports, empty = "No reports yet." }) {
  return (
    <div className="table-wrap">
      <table>
        <thead><tr><th>Report</th><th>Category</th><th>Submitted</th><th>Status</th><th /></tr></thead>
        <tbody>
          {reports.map((r) => (
            <tr key={r.id}>
              <td><strong>{r.title}</strong><small>{reportRef(r.id)} · {r.location}</small></td>
              <td>{CATEGORIES[r.category]}</td>
              <td>{formatDate(r.created_at)}</td>
              <td><Badge value={r.status} /></td>
              <td><a className="btn small" href={`#/reports/${r.id}`} aria-label="View report">›</a></td>
            </tr>
          ))}
          {!reports.length && <tr><td colSpan="5" className="muted">{empty}</td></tr>}
        </tbody>
      </table>
    </div>
  );
}
