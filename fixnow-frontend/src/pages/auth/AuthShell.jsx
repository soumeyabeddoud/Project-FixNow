import React from "react";
import Logo from "../../components/Logo.jsx";

export default function AuthShell({ children }) {
  return (
    <div className="auth">
      <section className="auth-side">
        <Logo />
        <div>
          <p className="eyebrow">Residence maintenance</p>
          <h2>Help is only<br />a report away.</h2>
          <p>Keep your university home safe and comfortable with fast, transparent maintenance support.</p>
        </div>
        <div className="help"><strong>Need urgent help?</strong><p>Contact campus security.</p></div>
      </section>
      <section className="auth-form">{children}</section>
    </div>
  );
}
