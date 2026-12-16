import React from "react";
import Sidebar from "./Sidebar.jsx";
import Header from "./Header.jsx";
import Footer from "./Footer.jsx";

export default function Layout({ path, children }) {
  return (
    <div className="layout">
      <Sidebar path={path} />
      <div className="main">
        <Header />
        <main className="content">{children}</main>
        <Footer />
      </div>
    </div>
  );
}
