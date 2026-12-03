# FixNow REST API — React integration contract

Base URL: `http://localhost:8000` (Docker publishes port 8000).

Interactive API: [`/api/docs/`](http://localhost:8000/api/docs/)  
OpenAPI schema: [`/api/schema/`](http://localhost:8000/api/schema/)

Import [`FixNow_React_Integration.postman_collection.json`](./FixNow_React_Integration.postman_collection.json)
into Postman. Set the role-specific username/password variables, run that
role's login request, and the collection stores its returned JWT variables for
the authenticated requests.

All JSON requests use `Content-Type: application/json`, except report photos,
which may be uploaded as `multipart/form-data`. Authenticated requests send:

```http
Authorization: Bearer <access-token>
```

The exact persisted role values are `STUDENT`, `ADMIN_1`, and `ADMIN_2`.
The role is read from the authenticated database user, never from a request
payload. Registration always creates `STUDENT`.

## Common response conventions

List endpoints use page-number pagination:

```json
{
  "count": 42,
  "next": "http://localhost:8000/api/reports/?page=2",
  "previous": null,
  "results": []
}
```

The default page size is 20. Use `?page=2` to request another page.

Typical errors:

| HTTP | Meaning | Example |
| --- | --- | --- |
| 400 | Invalid input or invalid business transition | `{"comment":["This field is required."]}` |
| 401 | Missing, expired, or invalid JWT | `{"detail":"Authentication credentials were not provided."}` |
| 403 | Authenticated user has the wrong role or ownership | `{"detail":"You do not have permission to perform this action."}` |
| 404 | Resource does not exist (or is not visible to this technician) | `{"detail":"Not found."}` |
| 405 | HTTP method is not supported on that route | DRF `detail` response |

Serializer validation responses are field-keyed. Some business-rule views use
`{"error":"..."}` or `{"detail":"..."}`; clients should handle all three
shapes (`detail`, `error`, and field-keyed errors). A successful delete returns
HTTP 204 with no body.

## Endpoint reference

`Public` means no JWT. All other listed roles require a valid access token.

### API discovery and account/authentication

| Method | Exact URL | Auth / role | Request JSON | Success |
| --- | --- | --- | --- | --- |
| GET | `/api/` | Public | — | API namespace links |
| GET | `/api/accounts/` | Public | — | Account route links |
| POST | `/api/accounts/register/` | Public | `username`, `email`, `password`; optional `first_name`, `last_name` | 201: `{"message":"Student account created successfully!","user":{"id":1,"username":"sam","first_name":"","last_name":"","email":"sam@example.com"}}` |
| POST | `/api/accounts/login/` | Public | `{"username":"sam","password":"..."}` | 200: `{"refresh":"<refresh>","access":"<access>"}` |
| POST | `/api/accounts/refresh/` | Public | `{"refresh":"<refresh>"}` | 200: `{"access":"<new-access>"}` |
| GET | `/api/accounts/profile/` | Any authenticated role | — | 200: current user object (see below) |
| PATCH | `/api/accounts/profile/` | Any authenticated role | Any of `first_name`, `last_name`, `email` | 200: updated current user object |
| POST | `/api/accounts/password/change/` | Any authenticated role | `{"old_password":"...","new_password":"..."}` | 200: `{"detail":"Password changed successfully.","access":"...","refresh":"..."}` |
| POST | `/api/accounts/admin/create/` | `ADMIN_1` | `username`, `email`, `password`, `role`; `specialty` required only for `ADMIN_2`; optional names | 201: user object (password omitted) |

The profile/admin user object contains `id`, `username`, `first_name`,
`last_name`, `email`, `role`, `specialty`, and `is_active`. Passwords must
satisfy Django's configured validators. Only `ADMIN_1` can create `ADMIN_1` or
`ADMIN_2` accounts; `ADMIN_2` requires a specialty (`ELECTRICIAN`, `CARPENTER`,
or `PLUMBER`).

Compatibility note: the existing project paths are `/profile/` and `/refresh/`.
No duplicate `/me/` or `/token/refresh/` aliases were added. There is no logout
endpoint because SimpleJWT token blacklisting is not installed/configured.
The client should discard its access and refresh tokens on logout. Existing
tokens are not revoked by a password change and remain valid until expiration.

### Reports

| Method | Exact URL | Auth / role | Request JSON | Success |
| --- | --- | --- | --- | --- |
| GET | `/api/reports/` | Any authenticated role; results are role-scoped | — | 200: paginated report objects |
| POST | `/api/reports/` | `STUDENT` | `title`, `description`, `location`; optional `category`, `photo` | 201: report object |
| GET | `/api/reports/{report_id}/` | Owner, `ADMIN_1`, or assigned `ADMIN_2` | — | 200: report object |
| PATCH | `/api/reports/{report_id}/` | Owning `STUDENT`, before review or while more info is requested | Editable report fields only | 200: report object |
| DELETE | `/api/reports/{report_id}/` | Owning `STUDENT`, status `Submitted` only | — | 204, no body |
| POST | `/api/reports/{report_id}/additional-info/` | Owning `STUDENT`, status `Needs More Info` | `{"comment":"..."}` (at least 3 characters) | 200: updated report object |

Report object:

```json
{
  "id": 41,
  "student_id": 7,
  "title": "Leaking sink",
  "description": "Water is leaking below the lab sink.",
  "category": "water",
  "location": "Building A, Room 12",
  "photo": null,
  "priority": "",
  "status": "Submitted",
  "created_at": "2026-11-25T10:00:00Z",
  "updated_at": "2026-11-25T10:00:00Z"
}
```

Categories are `water`, `electricity`, `elevator`, and `other`. Report statuses
are `Submitted`, `Verified`, `Forwarded`, `Assigned`, `Needs More Info`,
`In Progress`, `Resolved`, and `Rejected`. Priorities are `LOW`, `MEDIUM`,
`HIGH`, and `URGENT`.

Students cannot set `student_id`, `priority`, or `status` through report create
or update requests; attempting to do so returns 400. Admin 1 and Admin 2
administrative actions use their dedicated assignment routes.

Supported report-list filters (also available on the Admin 1 report list):

| Query parameter | Example | Notes |
| --- | --- | --- |
| `status` | `?status=Submitted` | Must match a report status exactly |
| `category` | `?category=water` | Must match a category value |
| `priority` | `?priority=HIGH` | Must match a priority value |
| `created_after` | `?created_after=2026-11-01` | Inclusive date, `YYYY-MM-DD` |
| `created_before` | `?created_before=2026-11-30` | Inclusive date, `YYYY-MM-DD` |
| `search` | `?search=sink` | Case-insensitive title, description, or location search |
| `page` | `?page=2` | Pagination page number |

Invalid filters/date ranges return 400.

### Workflow and status history

| Method | Exact URL | Auth / role | Request JSON | Success |
| --- | --- | --- | --- | --- |
| GET | `/api/workflow/reports/{report_id}/history/` | Owning `STUDENT`, `ADMIN_1`, or assigned `ADMIN_2` | — | 200: paginated history objects |
| PATCH | `/api/workflow/reports/{report_id}/status/` | `ADMIN_1` or assigned `ADMIN_2` | `{"status":"...","comment":"..."}` | 200: report transition result |
| POST | `/api/assignments/admin1/reports/{report_id}/request-info/` | `ADMIN_1` | `{"comment":"Please attach a photo."}` | 200: updated report object |
| POST | `/api/reports/{report_id}/additional-info/` | Owning `STUDENT`, when requested | `{"comment":"Additional information..."}` | 200: updated report object |
| POST | `/api/assignments/admin1/reports/{report_id}/reject/` | `ADMIN_1` | `{"comment":"Reason for rejection."}` | 200: updated report object |

These are the existing workflow URLs; the project does not define separate
`/workflow/.../request-information/`, `/provide-information/`, or `/reject/`
routes. Use the actual routes in this table.

History item:

```json
{
  "id": 91,
  "report": 41,
  "old_status": "Submitted",
  "new_status": "Verified",
  "changed_by": 2,
  "changed_by_name": "admin-one",
  "comment": "Inspection confirmed.",
  "created_at": "2026-11-25T10:15:00Z"
}
```

Admin 1 can use the status endpoint to verify, reject, or request more
information, subject to the existing transition rules and required comments.
Forwarding must use the assignment endpoint. Admin 2 may request `In Progress`
or `Resolved`; the route calls the assignment transition service so both
records stay consistent. Marking an assignment `RESOLVED` leaves the report
`In Progress` until Admin 1 confirms resolution.

### Admin 1: reports, technicians, and assignments

| Method | Exact URL | Auth / role | Request JSON | Success |
| --- | --- | --- | --- | --- |
| GET | `/api/assignments/admin1/reports/` | `ADMIN_1` | — | 200: paginated report objects |
| GET | `/api/assignments/admin1/reports/{report_id}/` | `ADMIN_1` | — | 200: report object with student details |
| GET | `/api/assignments/admin1/technicians/` | `ADMIN_1` | — | 200: paginated active technicians |
| GET | `/api/assignments/admin1/assignments/` | `ADMIN_1` | — | 200: paginated assignment objects |
| POST | `/api/assignments/admin1/reports/{report_id}/verify/` | `ADMIN_1` | Optional `{"comment":"Verified."}` | 200: report object |
| PATCH | `/api/assignments/admin1/reports/{report_id}/priority/` | `ADMIN_1`; report must be `Verified` | `{"priority":"HIGH"}` | 200: report object |
| POST | `/api/assignments/admin1/reports/{report_id}/assign/` | `ADMIN_1`; report must be `Verified` | `{"technician_id":12,"priority":"HIGH","comment":"Repair required."}` | 201: assignment object |
| POST | `/api/assignments/admin1/reports/{report_id}/request-info/` | `ADMIN_1` | `{"comment":"Please attach a photo."}` | 200: report object |
| POST | `/api/assignments/admin1/reports/{report_id}/reject/` | `ADMIN_1` | `{"comment":"Duplicate report."}` | 200: report object |
| POST | `/api/assignments/admin1/reports/{report_id}/confirm-resolution/` | `ADMIN_1`; technician must have resolved an assignment | Optional `{"comment":"Repair confirmed."}` | 200: report object |
| GET | `/api/assignments/admin1/reports/{report_id}/history/` | `ADMIN_1` | — | 200: paginated history objects |

The assignment-create endpoint requires an active `ADMIN_2` technician. Water
reports require a `PLUMBER`; electricity reports require an `ELECTRICIAN`.
Only one active assignment per report is allowed. Report filters and date
filters documented above also apply to the Admin 1 report list. Assignment
list accepts `status`, `created_after`, `created_before`, and `page`.
Technician list accepts `specialty` and `page`.

### Admin 2: technician assignments

| Method | Exact URL | Auth / role | Request JSON | Success |
| --- | --- | --- | --- | --- |
| GET | `/api/assignments/admin2/assignments/` | `ADMIN_2`; own assignments only | — | 200: paginated assignment objects |
| GET | `/api/assignments/admin2/assignments/{assignment_id}/` | Assigned `ADMIN_2` only | — | 200: assignment object |
| PATCH | `/api/assignments/admin2/assignments/{assignment_id}/status/` | Assigned `ADMIN_2` only | `{"status":"ACCEPTED","comment":"Accepted."}` | 200: updated assignment object |
| PATCH | `/api/assignments/admin2/assignments/{assignment_id}/schedule/` | Assigned `ADMIN_2` only | `{"estimated_date":"2026-12-01T10:00:00Z","estimated_duration_minutes":90,"comment":"Parts ordered."}` | 200: updated assignment object |
| GET | `/api/assignments/admin2/assignments/{assignment_id}/history/` | Assigned `ADMIN_2` only | — | 200: paginated report history |

`status` accepts `ASSIGNED`, `ACCEPTED`, `DECLINED`, `IN_PROGRESS`, `BLOCKED`,
or `RESOLVED`; the client sends the target status through the same PATCH route:

| Transition | Required prior assignment state | Extra validation |
| --- | --- | --- |
| `ACCEPTED` | `ASSIGNED` | — |
| `DECLINED` | `ASSIGNED` | Non-empty `comment` reason required |
| `IN_PROGRESS` | `ACCEPTED` or `BLOCKED` | — |
| `BLOCKED` | `ACCEPTED` or `IN_PROGRESS` | Non-empty `comment` reason required |
| `RESOLVED` | `IN_PROGRESS` | Admin 1 must separately confirm report resolution |

Declined and resolved assignments are closed. Other technicians receive 404
for an assignment they do not own. Assignment-list filters are `status`,
`created_after`, `created_before`, and `page`.

Assignment object:

```json
{
  "id": 15,
  "report": 41,
  "report_title": "Leaking sink",
  "assigned_to": 12,
  "technician": {
    "id": 12,
    "first_name": "Taylor",
    "last_name": "Tech",
    "email": "taylor@example.com",
    "specialty": "PLUMBER"
  },
  "assigned_by": 2,
  "status": "ASSIGNED",
  "estimated_date": null,
  "estimated_duration_minutes": null,
  "comment": "Repair required.",
  "created_at": "2026-11-25T10:20:00Z",
  "updated_at": "2026-11-25T10:20:00Z"
}
```

### Dashboards

| Method | Exact URL | Auth / role | Request | Success |
| --- | --- | --- | --- | --- |
| GET | `/api/student/dashboard/` | `STUDENT` | — | 200: counts `total`, `submitted`, `under_review`, `resolved`, `rejected` |
| GET | `/api/admin1/dashboard/` | `ADMIN_1` | — | 200: counts `total_reports`, `submitted`, `under_review`, `resolved`, `rejected`, `active_assignments` |
| GET | `/api/admin2/dashboard/` | `ADMIN_2` | — | 200: counts `total`, `assigned`, `accepted`, `in_progress`, `blocked`, `resolved` |

## Example React Axios client

Install Axios in the React project (`npm install axios`). Set
`VITE_API_BASE_URL=http://localhost:8000/api` in the frontend's local
environment. Never put backend secrets or database credentials in React.

The example stores short-lived tokens in `sessionStorage` for brevity. A
production application should consider keeping access tokens in memory and
using an appropriately protected refresh-token strategy.

```javascript
// src/api/client.js
import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api";

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const accessToken = sessionStorage.getItem("fixnow.access");
  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`;
  }
  return config;
});

let refreshInFlight;

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    const refreshToken = sessionStorage.getItem("fixnow.refresh");
    const isAuthRequest =
      original?.url?.includes("/accounts/login/") ||
      original?.url?.includes("/accounts/refresh/");

    if (
      error.response?.status !== 401 ||
      !original ||
      original._fixnowRetried ||
      isAuthRequest ||
      !refreshToken
    ) {
      return Promise.reject(error);
    }

    original._fixnowRetried = true;
    try {
      refreshInFlight ??= axios
        .post(`${API_BASE_URL}/accounts/refresh/`, { refresh: refreshToken })
        .then(({ data }) => {
          sessionStorage.setItem("fixnow.access", data.access);
          return data.access;
        })
        .finally(() => {
          refreshInFlight = undefined;
        });

      const newAccessToken = await refreshInFlight;
      original.headers.Authorization = `Bearer ${newAccessToken}`;
      return api(original);
    } catch (refreshError) {
      sessionStorage.removeItem("fixnow.access");
      sessionStorage.removeItem("fixnow.refresh");
      return Promise.reject(refreshError);
    }
  },
);

export function saveTokens({ access, refresh }) {
  sessionStorage.setItem("fixnow.access", access);
  sessionStorage.setItem("fixnow.refresh", refresh);
}

export function clearTokens() {
  sessionStorage.removeItem("fixnow.access");
  sessionStorage.removeItem("fixnow.refresh");
}
```

Service functions:

```javascript
// src/api/fixnow.js
import { api, saveTokens, clearTokens } from "./client";

export async function registerStudent(payload) {
  return (await api.post("/accounts/register/", payload)).data;
}

export async function login(username, password) {
  const { data } = await api.post("/accounts/login/", { username, password });
  saveTokens(data);
  return data;
}

export async function getMyProfile() {
  return (await api.get("/accounts/profile/")).data;
}

export async function logout() {
  // There is no server-side blacklist/logout endpoint in this project.
  clearTokens();
}

export async function listReports(params = {}) {
  return (await api.get("/reports/", { params })).data;
}

export async function createReport(payload) {
  return (await api.post("/reports/", payload)).data;
}

export async function getReport(reportId) {
  return (await api.get(`/reports/${reportId}/`)).data;
}

export async function getReportHistory(reportId, params = {}) {
  return (
    await api.get(`/workflow/reports/${reportId}/history/`, { params })
  ).data;
}

export async function assignReport(reportId, technicianId, priority, comment) {
  return (
    await api.post(`/assignments/admin1/reports/${reportId}/assign/`, {
      technician_id: technicianId,
      priority,
      comment,
    })
  ).data;
}

export async function updateAssignmentStatus(assignmentId, status, comment) {
  return (
    await api.patch(
      `/assignments/admin2/assignments/${assignmentId}/status/`,
      { status, comment },
    )
  ).data;
}
```

Example UI error handling:

```javascript
try {
  const page = await listReports({ status: "Submitted", page: 1 });
  setReports(page.results);
} catch (error) {
  const body = error.response?.data;
  const message =
    body?.detail ??
    body?.error ??
    Object.values(body ?? {}).flat().join(" ") ??
    "The FixNow API could not be reached.";
  setError(message);
}
```

## Migration and deployment notes

- Docker commands from the repository root:

  ```powershell
  docker compose up --build -d
  docker compose ps
  docker compose logs -f backend
  docker compose stop
  ```

- This Compose file starts the backend; MySQL is an external service on the
  configured Docker network.
- The inspected MySQL migration state has
  `accounts.0003_remove_customuser_phone_alter_customuser_email_and_more`
  unapplied. That migration removes the `phone` column and alters account
  constraints/choices. It was not applied. Reconcile this migration against
  the actual database schema and preserve existing phone data before applying
  any migration.
- No migration, flush, reset, or destructive database operation was run.
- CORS allows the React development origins
  `http://localhost:5173`, `http://127.0.0.1:5173`, and
  `http://localhost:3000`; unrestricted CORS is disabled.
- API roles do not automatically grant Django admin-site access. The `/admin/`
  site requires an account with Django `is_staff` (usually a separately
  provisioned superuser); this repository does not define default admin
  credentials.
- There is no assignment-specific history table. Assignment status and the
  current comment are returned on the assignment object; report status
  history is available through the workflow history endpoints.
