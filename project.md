Here’s a **Production-Ready Document (PRD)** for your **Recruiter Email System** using **FastAPI + MongoDB**, structured professionally for engineering teams and product stakeholders.

---

# 📄 Product Requirements Document (PRD)

## 🧠 Product Name

**Recruiter Email System**

---

## 📍 Purpose

To streamline the job application process by enabling users to send personalized emails (with resumes and cover letters) to recruiters, track communication, and follow up automatically. The system will also support filtering, logs, and scheduling capabilities.

---

## 🎯 Goals & Objectives

* Send emails with resume and cover letter attachments to recruiters.
* Track all communication and follow-ups.
* Automate follow-up reminders via scheduling.
* Securely manage recruiter and user data.
* Build a clean, async, modular backend ready for scale.

---

## 🧱 Tech Stack

| Layer            | Technology                 |
| ---------------- | -------------------------- |
| Framework        | FastAPI (async)            |
| Database         | MongoDB (with Motor)       |
| Emailing         | aiosmtplib / SendGrid      |
| Auth             | JWT, Bcrypt                |
| Background Tasks | APScheduler / Celery       |
| Deployment       | Docker, Uvicorn / Gunicorn |
| Validation       | Pydantic                   |

---

## 🏗️ Architecture Overview

```plaintext
+--------------+      +------------+       +------------+
|   Frontend   | ---> | FastAPI    | <---> | MongoDB    |
|   (Next.js)  |      | + Scheduler|       | (Recruiters|
+--------------+      +------------+       | + Logs)    |
        |                 |                    |
        ↓                 ↓                    ↓
User Auth        Email Sender Module     Background Jobs
```

---

## 🗂️ Backend Project Structure

```
backend/
├── main.py                  # FastAPI entry point
├── config.py                # Environment and secret settings
├── database.py              # MongoDB motor connection
├── auth/
│   ├── routes.py            # /login, /signup
│   ├── models.py            # User model
│   └── utils.py             # JWT, hashing
├── recruiter/
│   ├── routes.py            # CRUD APIs
│   ├── models.py            # Recruiter schema
│   └── services.py          # Business logic
├── emailer/
│   ├── routes.py            # /send-email, /send-follow-up
│   ├── templates/           # Jinja2 HTML email templates
│   └── utils.py             # Email sending utility
├── jobs/
│   └── scheduler.py         # Follow-up background jobs
├── middleware/
│   └── auth.py              # JWT token middleware
└── utils/
    └── response.py          # API response format
```

---

## 🔐 Authentication & Security

* JWT-based access control
* Passwords hashed with Bcrypt
* Email credentials stored securely via `.env`
* Rate limiting on `/login`
* Input validation on all API requests

---

## 📚 Database Schema (MongoDB)

### `users`

```json
{
  "_id": ObjectId,
  "email": "user@example.com",
  "hashedPassword": "...",
  "createdAt": ISODate
}
```

### `recruiters`

```json
{
  "_id": ObjectId,
  "name": "John Doe",
  "email": "john@company.com",
  "position": "HR Manager",
  "company": "Company Inc",
  "notes": "Contacted via LinkedIn",
  "lastFollowUp": ISODate,
  "followUpInterval": 7,  // in days
  "maxFollowUps": 3,
  "followUpsSent": 1,
  "contactLog": [
    {
      "timestamp": ISODate,
      "status": "email_sent",
      "notes": "Resume sent"
    }
  ]
}
```

---

## 📡 API Endpoints

### 🔐 Auth

* `POST /signup` – Create account
* `POST /login` – Authenticate user
* `POST /refresh` – Optional token refresh

### 👤 Recruiter CRUD

* `POST /add-recruiter`
* `GET /get-recruiters`
* `GET /recruiter/:id`
* `PUT /update-recruiter/:id`
* `DELETE /delete-recruiter/:id`

**Filters:**

* `/get-recruiters?followUpDue=true`
* `/get-recruiters?maxFollowUpsReached=true`

### 📧 Email

* `POST /send-email`

```json
{
  "recruiterId": "string",
  "subject": "string",
  "body": "string",
  "attachments": ["resume.pdf", "coverletter.pdf"]
}
```

* `POST /send-follow-up`

```json
{
  "recruiterId": "string"
}
```

---

## ⏲️ Scheduler (Follow-Up)

* **Run daily**
* Use APScheduler or Celery
* Find recruiters due for follow-up:

  * `today >= lastFollowUp + interval`
  * `followUpsSent < maxFollowUps`
* Trigger `/send-follow-up`
* Log event and update recruiter

---

## 📤 Email System

* SMTP via aiosmtplib or Gmail API / SendGrid
* HTML-based emails with Jinja2 templates
* Optional: Include inline styles or themes
* Retry mechanism on failure
* Track status in logs

---

## 🚢 Deployment

* Use `.env` to store:

  * DB URI
  * JWT secrets
  * Email credentials

### Docker

**Dockerfile**

* Multi-stage build
* Use Uvicorn for FastAPI app

**docker-compose.yml**

* API
* MongoDB
* Optional: Redis (for Celery queue)

### Reverse Proxy (Optional)

* Use Nginx or Traefik
* Serve frontend and backend
* TLS/SSL via Let's Encrypt

---

## ✅ Success Criteria

* ✅ Emails are reliably sent and logged
* ✅ Follow-ups work on schedule
* ✅ Users can CRUD recruiters
* ✅ Auth is secure and scalable
* ✅ Frontend can fetch, filter, and submit data

---

## 📈 Future Enhancements

* OAuth2 integration with Gmail for reply detection
* Redis-backed task queue
* Notification system (email or in-app)
* Email open tracking (with SendGrid)
* Dashboard with charts: sent, opened, replied


