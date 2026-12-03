// One function per backend endpoint.
import { request, requestAll } from "./client.js";

const post = (url, body) => request(url, { method: "POST", body });
const patch = (url, body) => request(url, { method: "PATCH", body });

export const accounts = {
  register: (body) => request("/accounts/register/", { method: "POST", body, auth: false }),
  login: (body) => request("/accounts/login/", { method: "POST", body, auth: false }),
  profile: () => request("/accounts/profile/"),
  updateProfile: (body) => patch("/accounts/profile/", body),
  changePassword: (body) => post("/accounts/password/change/", body),
  createStaff: (body) => post("/accounts/admin/create/", body),
};

export const reports = {
  list: (query = "") => requestAll(`/reports/${query}`),
  get: (id) => request(`/reports/${id}/`),
  create: (form) => post("/reports/", form),
  update: (id, form) => patch(`/reports/${id}/`, form),
  remove: (id) => request(`/reports/${id}/`, { method: "DELETE" }),
  addInfo: (id, comment) => post(`/reports/${id}/additional-info/`, { comment }),
  history: (id) => requestAll(`/workflow/reports/${id}/history/`),
};

export const dashboards = {
  student: () => request("/student/dashboard/"),
  admin1: () => request("/admin1/dashboard/"),
  admin2: () => request("/admin2/dashboard/"),
};

const A1 = "/assignments/admin1";
export const admin = {
  reports: (query = "") => requestAll(`${A1}/reports/${query}`),
  report: (id) => request(`${A1}/reports/${id}/`),
  technicians: () => requestAll(`${A1}/technicians/`),
  assignments: () => requestAll(`${A1}/assignments/`),
  verify: (id, comment) => post(`${A1}/reports/${id}/verify/`, { comment }),
  priority: (id, priority) => patch(`${A1}/reports/${id}/priority/`, { priority }),
  assign: (id, body) => post(`${A1}/reports/${id}/assign/`, body),
  requestInfo: (id, comment) => post(`${A1}/reports/${id}/request-info/`, { comment }),
  reject: (id, comment) => post(`${A1}/reports/${id}/reject/`, { comment }),
  confirm: (id, comment) => post(`${A1}/reports/${id}/confirm-resolution/`, { comment }),
  history: (id) => requestAll(`${A1}/reports/${id}/history/`),
};

const A2 = "/assignments/admin2/assignments";
export const tech = {
  assignments: () => requestAll(`${A2}/`),
  assignment: (id) => request(`${A2}/${id}/`),
  status: (id, status, comment = "") => patch(`${A2}/${id}/status/`, { status, comment }),
  schedule: (id, body) => patch(`${A2}/${id}/schedule/`, body),
  history: (id) => requestAll(`${A2}/${id}/history/`),
};
