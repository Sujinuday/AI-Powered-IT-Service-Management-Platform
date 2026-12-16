# ResolveIT – AI-Powered IT Service Management Platform

ResolveIT is a full-stack IT Service Management (ITSM) web application designed to help organizations manage IT support requests efficiently. Employees can raise support tickets, IT engineers can manage assigned issues, and administrators can monitor and manage the overall ticket workflow.

## 🚀 Features

- User registration and login
- JWT-based authentication
- Role-based access control
- Create and track IT support tickets
- Ticket categories and priority levels
- Ticket assignment to IT engineers
- Ticket status management
- Role-based ticket visibility

## 👥 User Roles

| Role | Responsibilities |
|---|---|
| Employee | Create tickets and track submitted issues |
| IT Support Engineer | View assigned tickets and update their status |
| Admin | View all tickets, assign engineers and manage ticket workflows |

## 🛠️ Technologies Used

**Frontend**
- React.js
- Vite
- JavaScript
- HTML
- CSS

**Backend**
- Python
- Django
- Django REST Framework
- JWT Authentication

**Database**
- PostgreSQL

**Tools**
- Git
- GitHub
- Visual Studio Code
- Postman

## 📁 Project Structure

```text
ResolveIT/
├── backend/
│   ├── accounts/
│   ├── assets/
│   ├── config/
│   ├── notifications/
│   ├── tickets/
│   ├── users/
│   └── manage.py
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── assets/
│       └── pages/
│
└── README.md
```

## ⚙️ Project Setup

### Backend Setup

```bash
cd backend
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Apply database migrations:

```bash
python manage.py migrate
```

Start the Django server:

```bash
python manage.py runserver
```

### Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

## 🔮 Future Enhancements

- AI-based ticket classification and priority suggestions
- SLA tracking and escalation
- Dashboard analytics and reports
- Email notifications
- Automated testing
- Docker-based deployment
- CI/CD integration

## 🎯 Project Objective

This project demonstrates practical full-stack development concepts, including REST API development, database integration, authentication, role-based authorization, and frontend-backend communication.

---

**Project Status:** In Development

**Developed by:** Sujin Raj U
