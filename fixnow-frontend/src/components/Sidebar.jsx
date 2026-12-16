import React from "react";
import Logo from "./Logo.jsx";
import { useAuth } from "../context/AuthContext.jsx";

const MENU = {
  STUDENT: ["Student portal", [["/dashboard", "Dashboard"], ["/reports", "My reports"], ["/reports/new", "＋ New report"]]],
  ADMIN_1: ["Administrator portal", [["/dashboard", "Dashboard"], ["/assignments", "Assignments"], ["/staff", "Staff accounts"]]],
  ADMIN_2: ["Maintenance staff portal", [["/dashboard", "Dashboard"]]],
};

export default function Sidebar({ path }) {
  const { user, logout } = useAuth();
  const [title, links] = MENU[user.role];
  return (
    <aside className="sidebar">
      <Logo />
      <p className="eyebrow">{title}</p>
      <nav>
        {links.map(([to, label]) => (
          <a key={to} href={`#${to}`} className={path === to ? "active" : ""}>{label}</a>
        ))}
        <a href="#/profile" className={path === "/profile" ? "active" : ""}>My profile</a>
      </nav>
      <div className="help"><strong>Need help?</strong><p>Contact Residence Support for urgent issues.</p></div>
      <button className="logout" onClick={logout}>⇥ Log out</button>
    </aside>
  );
}
