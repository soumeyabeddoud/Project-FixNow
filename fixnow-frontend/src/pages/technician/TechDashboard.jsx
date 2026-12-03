import React from "react";
import { Alert, Badge, PageTitle, Stats } from "../../components/ui.jsx";
import TaskActions from "./TaskActions.jsx";
import { dashboards, reports, tech } from "../../api/index.js";
import { useLoad } from "../../hooks.js";
import { CATEGORIES, reportRef } from "../../constants.js";

const OPEN = ["ASSIGNED", "ACCEPTED", "IN_PROGRESS", "BLOCKED"];

export default function TechDashboard() {
  const { data, error, loading, reload } = useLoad(async () => {
    const [stats, assignments, list] = await Promise.all([dashboards.admin2(), tech.assignments(), reports.list()]);
    return { stats, assignments, byId: Object.fromEntries(list.map((r) => [r.id, r])) };
  });
  if (loading) return <p>Loading…</p>;
  if (!data) return <Alert error={error} />;
  const { stats, assignments, byId } = data;
  const open = assignments.filter((a) => OPEN.includes(a.status));
  const closed = assignments.filter((a) => !OPEN.includes(a.status));

  return (
    <>
      <PageTitle eyebrow="Maintenance staff · My tasks" title="Today’s interventions" subtitle="View your assigned tasks and keep their progress up to date." />
      <Alert error={error} />
      <Stats items={[["Assigned to me", stats.assigned + stats.accepted], ["In progress", stats.in_progress], ["Blocked", stats.blocked], ["Completed", stats.resolved]]} />
      {open.map((a) => {
        const r = byId[a.report] || {};
        return (
          <div className="card queue task" key={a.id}>
            <div>
              <small>{reportRef(a.report)} · {CATEGORIES[r.category]}</small>
              <h4>{a.report_title} <Badge value={a.status} /> <Badge value={r.priority} /></h4>
              <p className="muted">{r.description}</p>
              <small>📍 {r.location}</small>
            </div>
            <div><a href={`#/tasks/${a.id}`}>View details</a><TaskActions task={a} onDone={reload} /></div>
          </div>
        );
      })}
      {!open.length && <div className="card center-msg">✓ You’re all caught up</div>}
      {closed.length > 0 && (
        <div className="card"><h3>Closed tasks</h3>
          {closed.map((a) => <p key={a.id}><a href={`#/tasks/${a.id}`}>{a.report_title}</a> <Badge value={a.status} /></p>)}
        </div>
      )}
    </>
  );
}
