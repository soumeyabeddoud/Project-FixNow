const BASE = (import.meta.env && import.meta.env.VITE_API_URL) || "http://localhost:8000/api";

export const tokens = {
  get access() { return localStorage.getItem("access"); },
  get refresh() { return localStorage.getItem("refresh"); },
  set({ access, refresh }) {
    if (access) localStorage.setItem("access", access);
    if (refresh) localStorage.setItem("refresh", refresh);
  },
  clear() { localStorage.removeItem("access"); localStorage.removeItem("refresh"); },
};

// Turns any Django REST error body into one readable sentence.
function errorText(data, status) {
  if (!data) return `Request failed (${status})`;
  const flat = (v) => (Array.isArray(v) ? v.map(flat).join(" ") : String(v));
  if (data.detail) return flat(data.detail);
  if (data.error) return flat(data.error);
  return Object.entries(data).map(([k, v]) => `${k}: ${flat(v)}`).join(" · ");
}

async function refreshAccess() {
  if (!tokens.refresh) return false;
  const res = await fetch(`${BASE}/accounts/refresh/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh: tokens.refresh }),
  });
  if (!res.ok) return false;
  tokens.set(await res.json());
  return true;
}

export async function request(path, { method = "GET", body, auth = true } = {}, retry = true) {
  const headers = {};
  const isForm = body instanceof FormData;
  if (body && !isForm) headers["Content-Type"] = "application/json";
  if (auth && tokens.access) headers.Authorization = `Bearer ${tokens.access}`;
  let res;
  try {
    res = await fetch(`${BASE}${path}`, {
      method, headers, body: body ? (isForm ? body : JSON.stringify(body)) : undefined,
    });
  } catch {
    throw new Error("Cannot reach the server. Is Django running on port 8000?");
  }
  if (res.status === 401 && auth) {
    if (retry && (await refreshAccess())) return request(path, { method, body, auth }, false);
    tokens.clear();
    window.dispatchEvent(new Event("fixnow:logout"));
  }
  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) throw new Error(errorText(data, res.status));
  return data;
}

// Follows DRF pagination so lists are complete.
export async function requestAll(path) {
  let page = 1;
  const items = [];
  for (;;) {
    const sep = path.includes("?") ? "&" : "?";
    const data = await request(`${path}${sep}page=${page}`);
    items.push(...data.results);
    if (!data.next) return items;
    page += 1;
  }
}

export const mediaUrl = (p) => (!p ? null : p.startsWith("http") ? p : `${BASE.replace(/\/api\/?$/, "")}${p}`);
