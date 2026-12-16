import React, { useState } from "react";
import { Alert, Field, PageTitle } from "../../components/ui.jsx";
import { accounts } from "../../api/index.js";
import { tokens } from "../../api/client.js";
import { useAuth } from "../../context/AuthContext.jsx";
import { useAction } from "../../hooks.js";

export default function Profile() {
  const { user, setUser } = useAuth();
  const info = useAction();
  const pass = useAction();
  const [form, setForm] = useState({ first_name: user.first_name, last_name: user.last_name, email: user.email, phone: user.phone || "" });
  const [pw, setPw] = useState({ old_password: "", new_password: "" });
  const [done, setDone] = useState("");

  const saveInfo = (e) => {
    e.preventDefault(); setDone("");
    info.run(async () => { setUser(await accounts.updateProfile(form)); setDone("profile"); });
  };
  const savePassword = (e) => {
    e.preventDefault(); setDone("");
    pass.run(async () => {
      tokens.set(await accounts.changePassword(pw));
      setPw({ old_password: "", new_password: "" }); setDone("password");
    });
  };

  return (
    <>
      <PageTitle eyebrow="Account" title="My profile" subtitle={`Username: ${user.username}`} />
      <form className="card" onSubmit={saveInfo}>
        <h3>Personal information</h3>
        <Alert error={info.error} success={done === "profile" && "Profile updated."} />
        {[["first_name", "First name"], ["last_name", "Last name"], ["email", "Email"], ["phone", "Phone"]].map(([k, l]) => (
          <Field key={k} label={l}><input required={k === "email"} type={k === "email" ? "email" : "text"} value={form[k]} onChange={(e) => setForm({ ...form, [k]: e.target.value })} /></Field>
        ))}
        <button className="btn primary" disabled={info.busy}>Save</button>
      </form>
      <form className="card" onSubmit={savePassword}>
        <h3>Change password</h3>
        <Alert error={pass.error} success={done === "password" && "Password changed."} />
        <Field label="Current password"><input type="password" required value={pw.old_password} onChange={(e) => setPw({ ...pw, old_password: e.target.value })} /></Field>
        <Field label="New password"><input type="password" required minLength="8" value={pw.new_password} onChange={(e) => setPw({ ...pw, new_password: e.target.value })} /></Field>
        <button className="btn primary" disabled={pass.busy}>Change password</button>
      </form>
    </>
  );
}
