import React, { useState } from "react";
import AuthShell from "./AuthShell.jsx";
import { Alert, Field } from "../../components/ui.jsx";
import { accounts } from "../../api/index.js";
import { useAuth } from "../../context/AuthContext.jsx";
import { useAction } from "../../hooks.js";

const FIELDS = [["username", "Username"], ["first_name", "First name"], ["last_name", "Last name"], ["email", "Email", "email"], ["password", "Password (8 characters minimum)", "password"]];

export default function Register() {
  const { login } = useAuth();
  const { busy, error, run } = useAction();
  const [form, setForm] = useState({ username: "", first_name: "", last_name: "", email: "", password: "" });

  const submit = (e) => {
    e.preventDefault();
    run(async () => { await accounts.register(form); await login(form.username, form.password); });
  };

  return (
    <AuthShell>
      <form onSubmit={submit}>
        <p className="eyebrow">Students</p>
        <h1>Create your account</h1>
        <Alert error={error} />
        {FIELDS.map(([name, label, type = "text"]) => (
          <Field key={name} label={label}>
            <input name={name} type={type} required value={form[name]} onChange={(e) => setForm({ ...form, [name]: e.target.value })} />
          </Field>
        ))}
        <button className="btn primary block" disabled={busy}>Register ›</button>
        <p className="muted">Already registered? <a href="#/login">Log in</a></p>
      </form>
    </AuthShell>
  );
}
