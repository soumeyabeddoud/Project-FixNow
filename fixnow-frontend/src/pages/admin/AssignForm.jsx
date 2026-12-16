import React, { useState } from "react";
import { Alert } from "../../components/ui.jsx";
import { admin } from "../../api/index.js";
import { PRIORITIES, REQUIRED_SPECIALTY, SPECIALTIES } from "../../constants.js";
import { useAction } from "../../hooks.js";

export default function AssignForm({ report, technicians, onDone }) {
  const { busy, error, run } = useAction();
  const [priority, setPriority] = useState(report.priority || "MEDIUM");
  const [technician, setTechnician] = useState("");
  const needed = REQUIRED_SPECIALTY[report.category];
  const allowed = technicians.filter((t) => !needed || t.specialty === needed);

  const changePriority = (value) => {
    setPriority(value);
    run(() => admin.priority(report.id, value));
  };
  const assign = () => run(async () => {
    await admin.assign(report.id, { technician_id: Number(technician), priority });
    await onDone();
  });

  return (
    <>
      <Alert error={error} />
      <div className="actions">
        <select aria-label="Priority" value={priority} onChange={(e) => changePriority(e.target.value)}>
          {PRIORITIES.map((p) => <option key={p}>{p}</option>)}
        </select>
        <select aria-label="Maintenance staff" value={technician} onChange={(e) => setTechnician(e.target.value)}>
          <option value="">{allowed.length ? "Select staff member" : "No matching staff"}</option>
          {allowed.map((t) => <option key={t.id} value={t.id}>{`${t.first_name} ${t.last_name}`.trim() || t.email} · {SPECIALTIES[t.specialty]}</option>)}
        </select>
        <button className="btn primary" disabled={busy || !technician} onClick={assign}>Assign</button>
      </div>
    </>
  );
}
