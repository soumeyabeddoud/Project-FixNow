# FixNow – University Residence Maintenance Management System

1- Project Overview

FixNow is a web-based maintenance management platform designed to improve the management of technical problems within university residences.

The platform connects students, administrators, and maintenance workers through a centralized system, making it easier to report problems, manage maintenance requests, assign tasks, and monitor their progress.

2- Project Objectives

- Simplify the reporting of maintenance problems.
- Improve communication between students and administration.
- Centralize maintenance requests and their information.
- Facilitate the assignment of maintenance tasks.
- Improve the monitoring and organization of maintenance operations.

3- User Roles

The system includes three main user roles:

- **Student:** Can submit maintenance reports, attach photos, and follow their requests.
- **Admin 1:** Responsible for managing reports, reviewing requests, and assigning maintenance tasks.
- **Admin 2 (Worker):** Responsible for handling assigned maintenance tasks according to their professional specialty.

### Admin 2 Specialties

- Electrician
- Plumber
- Carpenter

4- Main Features

- User registration and authentication.
- JWT-based authentication.
- Role-based access control.
- Maintenance report creation.
- Report details and image attachments.
- Reports management.
- Maintenance task assignment.
- Report status tracking.
- Administration dashboard.
- Separate interfaces according to user roles.

5- Technologies Used

### Backend
- Python
- Django
- Django REST Framework
- Simple JWT
- HTTP REST APIs

### Frontend
- React
- JavaScript
- HTML
- CSS

### Database
- SQLite

### Development Tools
- Visual Studio Code
- Postman
- Git and GitHub

6- System Architecture

FixNow follows a microservices-based architecture, separating authentication and account management from maintenance management.

### 1. Accounts Service (PC 1)

Responsible for:
- User registration and login.
- Account management.
- User roles and permissions.
- JWT token generation and validation.

### 2. Maintenance Service (PC 2)

Responsible for:
- Creating and managing maintenance reports.
- Accessing report details.
- Assigning maintenance tasks to Admin 2.
- Managing maintenance workflows.
- Tracking report statuses.

### Communication

The two Django services communicate through HTTP REST APIs.

JWT authentication is used to secure communication and control access to protected endpoints.

The React frontend communicates with the backend services through API requests.

7- Application Workflow

1. A student creates an account and logs into the platform.
2. The student submits a maintenance report with the required details and photos.
3. Admin 1 accesses and reviews the submitted reports.
4. Admin 1 assigns the maintenance task to Admin 2 according to the required specialty.
5. Admin 2 (Worker) accesses the assigned task and handles the maintenance operation.
6. The maintenance request status is updated and monitored throughout the process.

 8- Installation and Setup

### Backend Setup

1. Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
```

2. Navigate to the backend service directory.

3. Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

4. Install the required dependencies:

```bash
pip install -r requirements.txt
```

5. Apply database migrations:

```bash
python manage.py migrate
```

6. Start the Django development server:

```bash
python manage.py runserver
```

Repeat the setup for both backend services using their respective configurations.

### Frontend Setup

1. Navigate to the React frontend directory.
2. Install dependencies:

```bash
npm install
```

3. Start the development server using the script defined in `package.json`:

```bash
npm run dev
```

9-  Project Team

**Group 03**
- ABDI Meroua
- BEDDOUD Soumeya
- HASNI NourAsma

**Group 02**
- AOUALI Amane
- BOUDAOUI Marwa
- GARITI Feriel

10- Supervisor

**YAHIATENE Youcef**

11- Academic Project

Developed as part of a Software Engineering academic project.

---

**FixNow – Report. Track. Resolve.**
