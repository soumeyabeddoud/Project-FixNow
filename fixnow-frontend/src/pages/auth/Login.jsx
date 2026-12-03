import React, { useState } from "react";
import AuthShell from "./AuthShell.jsx";
import { Alert, Field } from "../../components/ui.jsx";
import { useAuth } from "../../context/AuthContext.jsx";
import { useAction } from "../../hooks.js";

export default function Login() {
  const { login } = useAuth();
  const { busy, error, run } = useAction();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [show, setShow] = useState(false);

  return (
    <AuthShell>
      <form onSubmit={(e) => { e.preventDefault(); run(() => login(username, password)); }}>
        <p className="eyebrow">Welcome back</p>
        <h1>Log in to FixNow</h1>
        <Alert error={error} />
        <Field label="Username"><input name="username" required value={username} onChange={(e) => setUsername(e.target.value)} /></Field>
        <Field label="Password">
          <div className="row">
            <input name="password" required type={show ? "text" : "password"} value={password} onChange={(e) => setPassword(e.target.value)} />
            <button type="button" className="btn small" onClick={() => setShow(!show)}>{show ? "Hide" : "Show"}</button>
          </div>
        </Field>
        <button className="btn primary block" disabled={busy}>Log in ›</button>
        <p className="muted">New student? <a href="#/register">Create an account</a></p>
      </form>
    </AuthShell>
  );
}
