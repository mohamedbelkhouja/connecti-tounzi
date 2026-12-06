# Connecti-Tounzi (Connecty)

A Django-based academic social networking and learning platform built as a **PFE (Projet de Fin d'Études)** to connect **Students**, **Teachers**, and **Other** community members in one place.

**Live App:** https://connecti-tounzi-production.up.railway.app

---

## Features

- **Role-Based Accounts & Email Verification**
  - Sign up as a **Student** (birth date, registration number, enrollment date, filière, class, group), **Teacher** (birth date, speciality, subjects taught), or **Other** (external student/teacher, graduate, or professional).
  - Email verification flow (`verify_email`) and password reset via email (`forgot_password`, `update_password`).
  - Profile management (`edit_profile`) and account deletion (`delete_account`).

- **Social Feed, Reels & Interactions**
  - Create, edit, and delete posts (`Post`, `PostContent`) with text, images, files, and videos (`reels`).
  - Like, comment, share (`PostShare`), and bookmark/save posts (`saves`).
  - Follow/unfollow users, view followers/following lists, and search users (`UserSearch`).

- **Academic Collaboration**
  - **Courses (`Cours`)**: Teachers can upload, edit, and delete course materials targeted by filière, class, and group; users can comment on courses (`CourComment`).
  - **Catch-up Sessions (`Rattrapage`)**: Teachers can publish catch-up session announcements by filière, class, and group.
  - **Q&A (`Question`, `Answer`)**: Users can send questions to other members and reply with answers.

- **Direct Messaging**
  - Built-in inbox (`inbox`) and direct one-to-one messaging (`Directs`, `SendDirect`).

- **Sentiment Analysis & Analytics Dashboard**
  - Automatic comment sentiment scoring (`Positive`, `Neutral`, `Negative`) powered by **VADER** (`vaderSentiment`).
  - Analytics dashboard (`dashboard`) and per-post statistics (`post_statistics`) generating sentiment histograms with **Matplotlib**.

---

## Tech Stack

- **Backend**: Python 3.11, Django 4.1.13
- **Database**: SQLite (`db.sqlite3` by default)
- **Analytics & NLP**: `vaderSentiment`, `pandas`, `matplotlib`
- **Frontend**: Django Templates, HTML/CSS, JavaScript, Font Awesome, Swiper.js
- **Production Serving**: Gunicorn, WhiteNoise

---

## Project Structure

```text
connecti-tounzi/
├── app/                  # Main Django app (models, views, urls, migrations)
├── pfe/                  # Django project configuration (settings, urls, wsgi, asgi)
├── templates/            # HTML templates (feed, auth, profile, courses, inbox, dashboard)
├── static/               # CSS, JS, fonts, and image assets
├── media/                # Uploaded user files, images, videos, and course documents
├── db.sqlite3            # SQLite database
├── manage.py             # Django management CLI
├── requirements.txt      # Python dependencies
└── Procfile              # Production start command (Gunicorn + collectstatic + migrate)
```

---

## Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/mohamedbelkhouja/connecti-tounzi.git
   cd connecti-tounzi
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   # Windows (PowerShell)
   .\venv\Scripts\Activate.ps1
   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations and run the server**
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

5. **Open in your browser**
   Visit `http://127.0.0.1:8000/`.

---

## Environment Variables (Production)

| Variable | Description | Default |
|---|---|---|
| `SECRET_KEY` | Django secret key | Development fallback key |
| `DEBUG` | Enable debug mode (`True` / `False`) | `True` locally, `False` on Railway |
| `ALLOWED_HOSTS` | Comma-separated allowed hosts | `*` |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated trusted origins | `https://*.up.railway.app,https://*.railway.app` |
| `EMAIL_HOST_USER` | SMTP username for verification/reset emails | Configured default |
| `EMAIL_HOST_PASSWORD` | SMTP app password | Configured default |
| `DEFAULT_FROM_EMAIL` | Sender email address | Configured default |

---

## Deployment (Railway)

Live deployment: https://connecti-tounzi-production.up.railway.app

This repository includes a `Procfile`, `.python-version`, `requirements.txt`, and WhiteNoise static file configuration for one-command deployment on Railway:

```bash
railway up
```

The `Procfile` automatically runs `collectstatic`, applies migrations, and starts Gunicorn on `$PORT`.
