import React, { useState } from "react";
import { useAuth } from "../context/AuthContext.jsx";

const ROLE_NAMES = { STUDENT: "Student", ADMIN_1: "Administrator", ADMIN_2: "Maintenance staff" };

export default function Header() {
  const { user } = useAuth();
  const [text, setText] = useState("");
  const name = `${user.first_name} ${user.last_name}`.trim() || user.username;
  const initials = name.split(" ").map((w) => w[0]).join("").slice(0, 2).toUpperCase();

  function submit(e) {
    e.preventDefault();
    const base = user.role === "STUDENT" ? "/reports" : "/dashboard";
    window.location.hash = `${base}?search=${encodeURIComponent(text.trim())}`;
  }

  return (
    <header className="header">
      {user.role !== "ADMIN_2" ? (
        <form onSubmit={submit}><input className="search" placeholder="Search reports…" value={text} onChange={(e) => setText(e.target.value)} /></form>
      ) : <span />}
      <a className="user" href="#/profile">
        <span className="avatar">{initials}</span>
        <span><strong>{name}</strong><small>{ROLE_NAMES[user.role]}</small></span>
      </a>
    </header>
  );
}
