import React, { useEffect, useState } from "react";
import { useAuth } from "./context/AuthContext.jsx";
import Layout from "./components/Layout.jsx";
import Home from "./pages/auth/Home.jsx";
import Login from "./pages/auth/Login.jsx";
import Register from "./pages/auth/Register.jsx";
import StudentDashboard from "./pages/student/StudentDashboard.jsx";
import MyReports from "./pages/student/MyReports.jsx";
import ReportForm from "./pages/student/ReportForm.jsx";
import AdminDashboard from "./pages/admin/AdminDashboard.jsx";
import Assignments from "./pages/admin/Assignments.jsx";
import CreateStaff from "./pages/admin/CreateStaff.jsx";
import TechDashboard from "./pages/technician/TechDashboard.jsx";
import TaskDetail from "./pages/technician/TaskDetail.jsx";
import ReportDetail from "./pages/common/ReportDetail.jsx";
import Profile from "./pages/common/Profile.jsx";

function useRoute() {
  const read = () => window.location.hash.slice(1) || "/";
  const [route, setRoute] = useState(read);
  useEffect(() => {
    const onChange = () => { setRoute(read()); window.scrollTo(0, 0); };
    window.addEventListener("hashchange", onChange);
    return () => window.removeEventListener("hashchange", onChange);
  }, []);
  return route;
}

export default function App() {
  const { user, loading } = useAuth();
  const route = useRoute();
  const [path, queryString] = route.split("?");
  const [, section, id, action] = path.split("/");
  const search = new URLSearchParams(queryString).get("search") || "";

  if (loading) return <p className="center-msg">Loading…</p>;
  if (!user) {
    if (section === "register") return <Register />;
    if (section === "login") return <Login />;
    return <Home />;
  }

  const role = user.role;
  let page;
  if (section === "profile") page = <Profile />;
  else if (section === "reports" && id === "new" && role === "STUDENT") page = <ReportForm />;
  else if (section === "reports" && action === "edit" && role === "STUDENT") page = <ReportForm key={id} id={id} />;
  else if (section === "reports" && id) page = <ReportDetail key={id} id={id} />;
  else if (section === "reports" && role === "STUDENT") page = <MyReports key={search} search={search} />;
  else if (role === "ADMIN_1") {
    if (section === "assignments") page = <Assignments />;
    else if (section === "staff") page = <CreateStaff />;
    else page = <AdminDashboard key={search} search={search} />;
  } else if (role === "ADMIN_2") {
    page = section === "tasks" && id ? <TaskDetail key={id} id={id} /> : <TechDashboard />;
  } else page = <StudentDashboard />;

  return <Layout path={path}>{page}</Layout>;
}
