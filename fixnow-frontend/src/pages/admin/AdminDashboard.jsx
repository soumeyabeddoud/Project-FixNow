import React, { useState } from "react";
import { Alert, Badge, PageTitle, Stats } from "../../components/ui.jsx";
import ReportTable from "../../components/ReportTable.jsx";
import ReviewActions from "./ReviewActions.jsx";
import AssignForm from "./AssignForm.jsx";
import { admin, dashboards } from "../../api/index.js";
import { useLoad } from "../../hooks.js";
import { CATEGORIES, PRIORITIES, STATUSES, reportRef } from "../../constants.js";

export default function AdminDashboard({ search }) {
  const [filter, setFilter] = useState({ status: "", category: "", priority: "" });
  const { data, error, loading, reload } = useLoad(async () => {
    const [stats, list, technicians, assignments] = await Promise.all([
      dashboards.admin1(),
      admin.reports(search ? `?search=${encodeURIComponent(search)}` : ""),
      admin.technicians(),
      admin.assignments(),
    ]);
    return { stats, list, technicians, assignments };
  });

  if (loading) return <p>Loading…</p>;
  if (!data) return <Alert error={error} />;
  const { stats, list, technicians, assignments } = data;
  const of = (r) => assignments.filter((a) => a.report === r.id);
  const review = list.filter((r) => r.status === "Submitted");
  const toAssign = list.filter((r) => r.status === "Verified");
  const toConfirm = list.filter((r) => r.status === "In Progress" && of(r).some((a) => a.status === "RESOLVED"));
  const urgent = list.filter((r) => r.priority === "URGENT" && !["Resolved", "Rejected"].includes(r.status));
  const shown = list.filter((r) => Object.entries(filter).every(([k, v]) => !v || r[k] === v));

  const queue = (title, items) => (
    <>
      <h3>{title}</h3>
      {items.map((r) => (
        <div className="card queue" key={r.id}>
          <div>
            <small>{reportRef(r.id)}</small>
            <h4><a href={`#/reports/${r.id}`}>{r.title}</a> <Badge value={r.status} /></h4>
            <p className="muted">{r.description}</p>
            <small>📍 {r.location} · {CATEGORIES[r.category]}</small>
          </div>
          <ReviewActions report={r} assignments={of(r)} onDone={reload} />
        </div>
      ))}
      {!items.length && <p className="muted">Nothing here.</p>}
    </>
  );

  return (
    <>
      <PageTitle eyebrow="Administrator · Report management" title="Maintenance reports" subtitle="Review submissions, verify details, set priority and assign maintenance staff." />
      <Alert error={error} />
      <Stats items={[["Awaiting review", stats.submitted], ["Ready to assign", toAssign.length], ["Urgent reports", urgent.length], ["Active assignments", stats.active_assignments], ["Resolved", stats.resolved], ["Total", stats.total_reports]]} />
      {queue("Review queue", review)}
      {toConfirm.length > 0 && queue("Waiting for your confirmation", toConfirm)}
      <h3>Ready to assign</h3>
      {toAssign.map((r) => (
        <div className="card queue" key={r.id}>
          <div><h4><a href={`#/reports/${r.id}`}>{r.title}</a></h4><small>{reportRef(r.id)} · {r.location} · {CATEGORIES[r.category]}</small></div>
          <AssignForm report={r} technicians={technicians} onDone={reload} />
        </div>
      ))}
      {!toAssign.length && <p className="muted">Nothing here.</p>}
      <div className="card">
        <div className="card-head">
          <h3>All submitted reports ({shown.length})</h3>
          <div className="actions">
            {[["status", STATUSES], ["category", Object.keys(CATEGORIES)], ["priority", PRIORITIES]].map(([key, values]) => (
              <select key={key} aria-label={key} value={filter[key]} onChange={(e) => setFilter({ ...filter, [key]: e.target.value })}>
                <option value="">All: {key}</option>
                {values.map((v) => <option key={v}>{v}</option>)}
              </select>
            ))}
          </div>
        </div>
        <ReportTable reports={shown} />
      </div>
    </>
  );
}
