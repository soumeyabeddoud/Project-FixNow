import React from "react";
import { Alert, Badge, PageTitle } from "../../components/ui.jsx";
import { admin } from "../../api/index.js";
import { useLoad } from "../../hooks.js";
import { formatDateTime } from "../../constants.js";

export default function Assignments() {
  const { data, error } = useLoad(() => Promise.all([admin.assignments(), admin.technicians()]));
  const [assignments, technicians] = data || [[], []];
  return (
    <>
      <PageTitle eyebrow="Administrator" title="Assignments" subtitle={`${technicians.length} active technicians`} />
      <Alert error={error} />
      <div className="card table-wrap">
        <table>
          <thead><tr><th>Report</th><th>Technician</th><th>Status</th><th>Planned</th></tr></thead>
          <tbody>
            {assignments.map((a) => (
              <tr key={a.id}>
                <td><a href={`#/reports/${a.report}`}>{a.report_title}</a>{a.comment && <small>{a.comment}</small>}</td>
                <td>{a.technician?.first_name} {a.technician?.last_name}<small>{a.technician?.specialty}</small></td>
                <td><Badge value={a.status} /></td>
                <td>{formatDateTime(a.estimated_date)}</td>
              </tr>
            ))}
            {!assignments.length && <tr><td colSpan="4" className="muted">No assignments yet.</td></tr>}
          </tbody>
        </table>
      </div>
    </>
  );
}
