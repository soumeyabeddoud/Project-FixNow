// Values must match the Django models exactly.
export const CATEGORIES = { water: "Plumbing (water)", electricity: "Electrical", carpentry: "Carpentry", elevator: "Elevator", other: "Other" };
export const PRIORITIES = ["LOW", "MEDIUM", "HIGH", "URGENT"];
export const SPECIALTIES = { ELECTRICIAN: "Electrician", CARPENTER: "Carpenter", PLUMBER: "Plumber" };
export const REQUIRED_SPECIALTY = { water: "PLUMBER", electricity: "ELECTRICIAN", carpentry: "CARPENTER" };
export const STATUSES = ["Submitted", "Verified", "Needs More Info", "Forwarded", "Assigned", "In Progress", "Resolved", "Rejected"];

export const formatDate = (d) => (d ? new Date(d).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" }) : "—");
export const formatDateTime = (d) => (d ? new Date(d).toLocaleString("en-GB", { dateStyle: "medium", timeStyle: "short" }) : "—");
export const formatDuration = (start, end) => {
  if (!start || !end) return "—";
  const mins = Math.max(0, Math.round((new Date(end) - new Date(start)) / 60000));
  if (mins < 60) return `${mins} min`;
  const h = Math.floor(mins / 60);
  const m = mins % 60;
  return h < 24 ? (m ? `${h}h ${m}m` : `${h}h`) : `${Math.floor(h / 24)}d ${h % 24}h`;
};
export const reportRef = (id) => `FN-${String(id).padStart(4, "0")}`;
