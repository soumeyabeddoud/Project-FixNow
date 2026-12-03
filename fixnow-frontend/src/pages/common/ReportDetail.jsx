import React, { useState } from "react";
import { Alert, Badge, Field, PageTitle } from "../../components/ui.jsx";
import HistoryList from "../../components/HistoryList.jsx";
import ReviewActions from "../admin/ReviewActions.jsx";
import AssignForm from "../admin/AssignForm.jsx";
import { admin, reports } from "../../api/index.js";
import { mediaUrl } from "../../api/client.js";
import { useAuth } from "../../context/AuthContext.jsx";
import { useAction, useLoad } from "../../hooks.js";
import { CATEGORIES, formatDateTime, formatDuration, reportRef } from "../../constants.js";

export default function ReportDetail({ id }) {
  const { user } = useAuth();
  const isAdmin = user.role === "ADMIN_1";
  const { busy, error: actionError, run } = useAction();
  const [info, setInfo] = useState("");
  const { data, error, loading, reload } = useLoad(async () => {
    const [report, history, technicians, assignments] = await Promise.all([
      isAdmin ? admin.report(id) : reports.get(id),
      isAdmin ? admin.history(id) : reports.history(id),
      isAdmin ? admin.technicians() : [],
      isAdmin ? admin.assignments() : [],
    ]);
    return { report, history, technicians, assignments: assignments.filter((a) => a.report === report.id) };
  }, [id]);

  if (loading) return <p>Loading…</p>;
  if (!data) return <Alert error={error} />;
  const { report: r, history, technicians, assignments } = data;
  const isStudent = user.role === "STUDENT";
  const request = [...history].reverse().find((h) => h.new_status === "Needs More Info");
  const resolvedEntry = [...history].reverse().find((h) => h.new_status === "Resolved");
  const delayLabel = r.status === "Resolved"
    ? `Resolved in ${formatDuration(r.created_at, resolvedEntry?.created_at || r.updated_at)}`
    : r.status !== "Rejected"
      ? `Open for ${formatDuration(r.created_at, Date.now())}`
      : null;

  const sendInfo = (e) => {
    e.preventDefault();
    run(async () => { await reports.addInfo(id, info); setInfo(""); await reload(); });
  };
  const remove = () => {
    if (!window.confirm("Delete this report?")) return;
    run(async () => { await reports.remove(id); window.location.hash = "#/reports"; });
  };

  return (
    <>
      <PageTitle eyebrow={reportRef(r.id)} title={r.title} subtitle={`Submitted ${formatDateTime(r.created_at)}`}>
        {isStudent && ["Submitted", "Needs More Info"].includes(r.status) && <a className="btn" href={`#/reports/${r.id}/edit`}>Edit</a>}
        {isStudent && r.status === "Submitted" && <button className="btn danger" disabled={busy} onClick={remove}>Delete</button>}
      </PageTitle>
      <Alert error={actionError || error} />
      <div className="card">
        <p><Badge value={r.status} /> <Badge value={r.priority} /></p>
        <p className="pre">{r.description}</p>
        <p className="muted">📍 {r.location} · {CATEGORIES[r.category]}{r.student_email ? ` · ${r.student_email}` : ""}{delayLabel ? ` · ⏱ ${delayLabel}` : ""}</p>
        {r.photo && <img className="photo" src={mediaUrl(r.photo)} alt="Reported issue" />}
      </div>

      {isStudent && r.status === "Needs More Info" && (
        <form className="card" onSubmit={sendInfo}>
          <h3>More information requested</h3>
          {request && <p>{request.comment}</p>}
          <Field label="Your answer"><textarea required minLength="3" value={info} onChange={(e) => setInfo(e.target.value)} /></Field>
          <button className="btn primary" disabled={busy}>Send</button>
        </form>
      )}

      {isAdmin && (
        <>
          <div className="card"><h3>Actions</h3><ReviewActions report={r} assignments={assignments} onDone={reload} /></div>
          {r.status === "Verified" && <div className="card"><h3>Assign maintenance staff</h3><AssignForm report={r} technicians={technicians} onDone={reload} /></div>}
          {assignments.length > 0 && (
            <div className="card"><h3>Assignments</h3>
              {assignments.map((a) => (
                <p key={a.id}>{a.technician?.first_name} {a.technician?.last_name} <Badge value={a.status} />
                  {a.estimated_date && ` · planned ${formatDateTime(a.estimated_date)} (${a.estimated_duration_minutes} min)`}
                  {a.comment && <small>{a.comment}</small>}
                </p>
              ))}
            </div>
          )}
        </>
      )}
      <HistoryList items={history} />
    </>
  );
}
