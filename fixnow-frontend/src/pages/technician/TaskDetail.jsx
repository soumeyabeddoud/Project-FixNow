import React, { useState } from "react";
import { Alert, Badge, Field, PageTitle } from "../../components/ui.jsx";
import HistoryList from "../../components/HistoryList.jsx";
import TaskActions from "./TaskActions.jsx";
import { reports, tech } from "../../api/index.js";
import { mediaUrl } from "../../api/client.js";
import { useAction, useLoad } from "../../hooks.js";
import { formatDateTime, reportRef } from "../../constants.js";

export default function TaskDetail({ id }) {
  const { busy, error: saveError, run } = useAction();
  const [plan, setPlan] = useState({ date: "", minutes: "", comment: "" });
  const { data, error, loading, reload } = useLoad(async () => {
    const [task, history] = await Promise.all([tech.assignment(id), tech.history(id)]);
    return { task, history, report: await reports.get(task.report) };
  }, [id]);
  if (loading) return <p>Loading…</p>;
  if (!data) return <Alert error={error} />;
  const { task, report, history } = data;

  const save = (e) => {
    e.preventDefault();
    run(async () => {
      const body = { estimated_date: new Date(plan.date).toISOString(), estimated_duration_minutes: Number(plan.minutes) };
      if (plan.comment) body.comment = plan.comment;
      await tech.schedule(id, body);
      await reload();
    });
  };

  return (
    <>
      <PageTitle eyebrow={reportRef(report.id)} title={report.title} subtitle={report.location}><a className="btn" href="#/dashboard">‹ Back</a></PageTitle>
      <div className="card">
        <p><Badge value={task.status} /> <Badge value={report.priority} /></p>
        <p className="pre">{report.description}</p>
        {report.photo && <img className="photo" src={mediaUrl(report.photo)} alt="Reported issue" />}
        {task.comment && <p className="muted">Note: {task.comment}</p>}
        <TaskActions task={task} onDone={reload} />
      </div>
      {!["RESOLVED", "DECLINED"].includes(task.status) && (
        <form className="card" onSubmit={save}>
          <h3>Repair schedule</h3>
          <p className="muted">Current: {formatDateTime(task.estimated_date)}{task.estimated_duration_minutes && ` · ${task.estimated_duration_minutes} min`}</p>
          <Alert error={saveError} />
          <Field label="Date and time"><input type="datetime-local" required value={plan.date} onChange={(e) => setPlan({ ...plan, date: e.target.value })} /></Field>
          <Field label="Estimated duration (minutes)"><input type="number" min="1" required value={plan.minutes} onChange={(e) => setPlan({ ...plan, minutes: e.target.value })} /></Field>
          <Field label="Comment"><input value={plan.comment} onChange={(e) => setPlan({ ...plan, comment: e.target.value })} /></Field>
          <button className="btn primary" disabled={busy}>Save schedule</button>
        </form>
      )}
      <HistoryList items={history} />
    </>
  );
}
