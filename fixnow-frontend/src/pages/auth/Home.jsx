import React from "react";
import Logo from "../../components/Logo.jsx";
import Footer from "../../components/Footer.jsx";

export default function Home() {
  return (
    <div className="home">
      <header><Logo /><a className="btn ghost" href="#/login">Log in</a></header>
      <main>
        <p className="eyebrow">University residence support</p>
        <h1>Report it.<br /><span>We’ll fix it.</span></h1>
        <p>A simple way to report maintenance issues in your residence and follow every step until they’re resolved.</p>
        <a className="btn primary" href="#/register">Get started ›</a>
      </main>
      <Footer />
    </div>
  );
}
