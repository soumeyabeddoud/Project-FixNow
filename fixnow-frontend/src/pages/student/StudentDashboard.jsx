import React from "react";
import { Alert, PageTitle, Stats } from "../../components/ui.jsx";
import ReportTable from "../../components/ReportTable.jsx";
import { dashboards, reports } from "../../api/index.js";
import { useAuth } from "../../context/AuthContext.jsx";
import { useLoad } from "../../hooks.js";

export default function StudentDashboard() {
  const { user } = useAuth();
  const { data, error } = useLoad(() => Promise.all([dashboards.student(), reports.list()]));
  const [stats, list] = data || [{}, []];
  const inProgress = list.filter((r) => r.status === "In Progress").length;

  return (
    <>
      <PageTitle eyebrow={new Date().toDateString()} title={`Welcome, ${user.first_name || user.username}`} subtitle="Here’s what’s happening with your maintenance reports.">
        <a className="btn primary" href="#/reports/new">＋ New report</a>
      </PageTitle>
      <Alert error={error} />
      <Stats items={[["Total reports", stats.total], ["Awaiting review", stats.submitted], ["In progress", inProgress], ["Resolved", stats.resolved]]} />
      <div className="card">
        <div className="card-head"><h3>Recent reports</h3><a href="#/reports">View all ›</a></div>
        <ReportTable reports={list.slice(0, 5)} />
      </div>
      <div className="alert warn"><strong>Is it an emergency?</strong> For fire, flooding, gas leaks or immediate danger, contact campus security.</div>
    </>
  );
}
