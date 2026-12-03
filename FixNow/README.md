# FixNow Django REST API

FixNow is a three-role university fault-reporting backend:

- `STUDENT`: submits and tracks reports.
- `ADMIN_1`: reviews, verifies, rejects, requests information, prioritizes, and forwards reports.
- `ADMIN_2`: technician who accepts, schedules, updates, blocks, and resolves assignments.

## Technology

- Django 6
- Django REST Framework
- SimpleJWT
- django-cors-headers
- drf-spectacular
- Pillow
- MySQL (development SQLite is supported)

## Setup

```powershell
cd C:\Users\HP\Documents\FixNow
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
```

Configure `.env`, then run migrations:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

For local testing without MySQL set `DB_ENGINE=sqlite` in `.env`.

## API and Authentication

- Swagger: `http://127.0.0.1:8000/api/docs/`
- OpenAPI schema: `http://127.0.0.1:8000/api/schema/`
- Login: `POST /api/accounts/login/`
- Refresh: `POST /api/accounts/refresh/`

Send authenticated requests as:

```http
Authorization: Bearer ACCESS_TOKEN
```

## Main Endpoints

### Accounts

| Method | URL | Role |
| --- | --- | --- |
| POST | `/api/accounts/register/` | Public |
| POST | `/api/accounts/login/` | Public |
| POST | `/api/accounts/refresh/` | Public |
| GET/PATCH | `/api/accounts/profile/` | Authenticated |
| POST | `/api/accounts/password/change/` | Authenticated |
| POST | `/api/accounts/admin/create/` | ADMIN_1 |

### Reports

| Method | URL | Role |
| --- | --- | --- |
| GET/POST | `/api/reports/` | Authenticated / STUDENT create |
| GET/PATCH/DELETE | `/api/reports/<id>/` | Owner or authorized role |
| POST | `/api/reports/<id>/additional-info/` | STUDENT |
| GET | `/api/student/dashboard/` | STUDENT |
| GET | `/api/admin1/dashboard/` | ADMIN_1 |
| GET | `/api/admin2/dashboard/` | ADMIN_2 |

The reports collection accepts `status`, `category`, `priority`, and `search` query parameters.

### Administration

| Method | URL | Role |
| --- | --- | --- |
| GET | `/api/assignments/admin1/reports/` | ADMIN_1 |
| GET | `/api/assignments/admin1/reports/<id>/` | ADMIN_1 |
| GET | `/api/assignments/admin1/technicians/` | ADMIN_1 |
| POST | `/api/assignments/admin1/reports/<id>/verify/` | ADMIN_1 |
| PATCH | `/api/assignments/admin1/reports/<id>/priority/` | ADMIN_1 |
| POST | `/api/assignments/admin1/reports/<id>/assign/` | ADMIN_1 |
| POST | `/api/assignments/admin1/reports/<id>/request-info/` | ADMIN_1 |
| POST | `/api/assignments/admin1/reports/<id>/reject/` | ADMIN_1 |
| POST | `/api/assignments/admin1/reports/<id>/confirm-resolution/` | ADMIN_1 |
| GET | `/api/assignments/admin1/reports/<id>/history/` | ADMIN_1 |

### Technician

| Method | URL | Role |
| --- | --- | --- |
| GET | `/api/assignments/admin2/assignments/` | ADMIN_2 |
| GET | `/api/assignments/admin2/assignments/<id>/` | ADMIN_2 |
| PATCH | `/api/assignments/admin2/assignments/<id>/status/` | ADMIN_2 |
| PATCH | `/api/assignments/admin2/assignments/<id>/schedule/` | ADMIN_2 |
| GET | `/api/assignments/admin2/assignments/<id>/history/` | ADMIN_2 |

### Status History

| Method | URL | Role |
| --- | --- | --- |
| GET | `/api/workflow/reports/<id>/history/` | Authorized viewer |
| PATCH | `/api/workflow/reports/<id>/status/` | Role-specific workflow action |

## Example Registration

```json
{
  "username": "student1",
  "first_name": "Test",
  "last_name": "Student",
  "email": "student1@example.com",
  "password": "StrongPass123!"
}
```

## Example Report

```json
{
  "title": "Water leak in classroom",
  "description": "There is a leaking pipe under the sink.",
  "category": "water",
  "location": "Building A, Room 104"
}
```

Uploaded photos use `multipart/form-data` with the `photo` field.

## Validation

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Set `DB_ENGINE=sqlite` to run tests locally without MySQL. Configure MySQL credentials in `.env` for production-like development.
