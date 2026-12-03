import React from "react";

export const PageTitle = ({ eyebrow, title, subtitle, children }) => (
  <div className="page-title">
    <div>
      <p className="eyebrow">{eyebrow}</p>
      <h1>{title}</h1>
      {subtitle && <p className="muted">{subtitle}</p>}
    </div>
    <div className="actions">{children}</div>
  </div>
);

export const Stats = ({ items }) => (
  <div className="stats">
    {items.map(([label, value]) => (
      <div className="card stat" key={label}><small>{label}</small><strong>{String(value ?? 0).padStart(2, "0")}</strong></div>
    ))}
  </div>
);

export const Badge = ({ value }) =>
  value ? <span className={`badge b-${value.toLowerCase().replace(/[ _]+/g, "-")}`}>{value.replace("_", " ")}</span> : null;

export const Alert = ({ error, success }) => (
  <>
    {error && <div className="alert error" role="alert">{error}</div>}
    {success && <div className="alert success" role="status">{success}</div>}
  </>
);

export const Field = ({ label, children }) => (
  <label className="field"><span>{label}</span>{children}</label>
);
