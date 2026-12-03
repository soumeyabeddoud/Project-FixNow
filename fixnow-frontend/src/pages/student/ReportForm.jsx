import React, { useEffect, useState } from "react";
import { Alert, Field, PageTitle } from "../../components/ui.jsx";
import { reports } from "../../api/index.js";
import { CATEGORIES } from "../../constants.js";
import { useAction } from "../../hooks.js";

export default function ReportForm({ id }) {
  const { busy, error, run } = useAction();
  const [form, setForm] = useState({ title: "", description: "", category: "", location: "" });
  const [photo, setPhoto] = useState(null);
  const [loadError, setLoadError] = useState("");
  const set = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  useEffect(() => {
    if (!id) return;
    reports.get(id)
      .then((r) => setForm({ title: r.title, description: r.description, category: r.category, location: r.location }))
      .catch((e) => setLoadError(e.message));
  }, [id]);

  const submit = (e) => {
    e.preventDefault();
    run(async () => {
      if (photo && photo.size > 10 * 1024 * 1024) throw new Error("The photo must be 10 MB or smaller.");
      const body = new FormData();
      Object.entries(form).forEach(([k, v]) => body.append(k, v));
      if (photo) body.append("photo", photo);
      const saved = id ? await reports.update(id, body) : await reports.create(body);
      window.location.hash = `#/reports/${saved.id}`;
    });
  };

  return (
    <>
      <PageTitle eyebrow="Reports" title={id ? "Edit your report" : "Report a maintenance issue"} subtitle="Give us the details below and our team will review your report." />
      <Alert error={error || loadError} />
      <form className="card" onSubmit={submit}>
        <div className="step"><h3><b>1</b> Issue details</h3><div>
          <Field label="Report title *"><input name="title" required minLength="3" value={form.title} onChange={set} placeholder="e.g. Water leak under kitchen sink" /></Field>
          <Field label="Description *"><textarea name="description" required minLength="10" rows="4" value={form.description} onChange={set} placeholder="Describe the problem and anything else we should know…" /></Field>
          <Field label="Category *">
            <select name="category" required value={form.category} onChange={set}>
              <option value="">Select a category</option>
              {Object.entries(CATEGORIES).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </select>
          </Field>
        </div></div>
        <div className="step"><h3><b>2</b> Location</h3><div>
          <Field label="Precise location *"><input name="location" required value={form.location} onChange={set} placeholder="Residence, building, floor and room" /></Field>
        </div></div>
        <div className="step"><h3><b>3</b> Add a photo</h3><div>
          <Field label="Optional · PNG or JPG up to 10 MB"><input type="file" accept="image/png,image/jpeg" onChange={(e) => setPhoto(e.target.files[0] || null)} /></Field>
        </div></div>
        <div className="actions end">
          <a className="btn" href="#/reports">Cancel</a>
          <button className="btn primary" disabled={busy}>{id ? "Save changes" : "Submit report ›"}</button>
        </div>
      </form>
    </>
  );
}
