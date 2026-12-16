import React, { useState } from "react";
import { Alert, PageTitle } from "../../components/ui.jsx";
import ReportTable from "../../components/ReportTable.jsx";
import { reports } from "../../api/index.js";
import { useLoad } from "../../hooks.js";

// Figma tabs mapped to the backend statuses.
const TABS = {
  "All reports": null,
  Submitted: ["Submitted"],
  Pending: ["Verified", "Needs More Info", "Forwarded", "Assigned"],
  "In progress": ["In Progress"],
  Resolved: ["Resolved"],
  Rejected: ["Rejected"],
};

export default function MyReports({ search }) {
  const [tab, setTab] = useState("All reports");
  const { data, error, loading } = useLoad(() => reports.list(search ? `?search=${encodeURIComponent(search)}` : ""));
  const list = (data || []).filter((r) => !TABS[tab] || TABS[tab].includes(r.status));

  return (
    <>
      <PageTitle eyebrow="Reports" title="My maintenance reports" subtitle={search ? `Results for “${search}”` : "Track every issue you’ve submitted and view the latest updates."}>
        <a className="btn primary" href="#/reports/new">＋ New report</a>
      </PageTitle>
      <Alert error={error} />
      <div className="tabs">
        {Object.keys(TABS).map((t) => <button key={t} className={t === tab ? "active" : ""} onClick={() => setTab(t)}>{t}</button>)}
      </div>
      <div className="card"><ReportTable reports={list} empty={loading ? "Loading…" : "No reports here."} /></div>
    </>
  );
}
