import React, { useState } from "react";
import { Alert, Field, PageTitle } from "../../components/ui.jsx";
import { accounts } from "../../api/index.js";
import { SPECIALTIES } from "../../constants.js";
import { useAction } from "../../hooks.js";

const EMPTY = { username: "", first_name: "", last_name: "", email: "", password: "", role: "ADMIN_2", specialty: "PLUMBER" };

export default function CreateStaff() {
  const { busy, error, run } = useAction();
  const [form, setForm] = useState(EMPTY);
  const [success, setSuccess] = useState("");
  const set = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const submit = (e) => {
    e.preventDefault(); setSuccess("");
    run(async () => {
      const body = { ...form };
      if (body.role !== "ADMIN_2") delete body.specialty;
      const user = await accounts.createStaff(body);
      setSuccess(`Account “${user.username}” created.`); setForm(EMPTY);
    });
  };

  return (
    <>
      <PageTitle eyebrow="Administrator" title="Create a staff account" />
      <form className="card" onSubmit={submit}>
        <Alert error={error} success={success} />
        {[["username", "Username"], ["first_name", "First name"], ["last_name", "Last name"], ["email", "Email", "email"], ["password", "Password", "password"]].map(([k, l, t = "text"]) => (
          <Field key={k} label={l}><input name={k} type={t} required value={form[k]} onChange={set} /></Field>
        ))}
        <Field label="Role">
          <select name="role" value={form.role} onChange={set}><option value="ADMIN_2">Technician</option><option value="ADMIN_1">Administrator</option></select>
        </Field>
        {form.role === "ADMIN_2" && (
          <Field label="Specialty">
            <select name="specialty" value={form.specialty} onChange={set}>{Object.entries(SPECIALTIES).map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select>
          </Field>
        )}
        <button className="btn primary" disabled={busy}>Create account</button>
      </form>
    </>
  );
}
