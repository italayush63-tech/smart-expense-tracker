# Smart Expense Tracker

A full-stack expense tracker: Django REST Framework API with JWT auth, plus a single-page HTML/JS frontend served by Django. Log expenses in seconds, set monthly category budgets, and see where the money went.

Live demo: https://smart-expense-tracker-hazel-psi.vercel.app — demo login `demo` / `demo12345`.

## What it does

- JWT authentication: register, login, refresh
- Per-user expenses, categories and monthly budgets
- Monthly summary with category breakdown and budget alerts (ok / warning / exceeded)
- Filtering by date range, category and amount, plus search, sorting and pagination
- Swagger API docs at `/api/docs/`
- Automated test suite (`python manage.py test`)

Stack: Python, Django 5.2, Django REST Framework, SimpleJWT, django-filter, drf-spectacular, PostgreSQL (or SQLite locally), plain HTML/CSS/JS.

## Run it locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo       # creates the demo account and sample expenses
python manage.py runserver
```

App: http://127.0.0.1:8000/ · API docs: http://127.0.0.1:8000/api/docs/

Without `DATABASE_URL` the app uses a local `db.sqlite3`, which is fine for development.

## Deploy to Vercel

**1. Get a database.** Vercel's filesystem is read-only and serverless, so SQLite cannot persist there. Create a free Postgres at https://neon.tech and copy its connection string.

**2. Deploy.** Either:

```bash
npm install -g vercel
vercel --prod
```

or drag this folder onto https://vercel.com/new.

**3. Add the database URL** in **Project → Settings → Environment Variables**:

```
DATABASE_URL = postgresql://...neon.tech/...?sslmode=require
```

**4. Redeploy** so the build can run migrations. `vercel.json` already runs:

```
python manage.py migrate --noinput && python manage.py seed_demo
```

so the first deploy comes up with tables and the demo account ready.

That is the whole setup: no other services, no extra infrastructure.

## Environment variables

| Name | Required | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | On Vercel, yes | Postgres connection string. Without it the app falls back to ephemeral SQLite in `/tmp` and data disappears between requests. |
| `DJANGO_SECRET_KEY` | Recommended | Defaults to the development key. Set a long random string for a public deployment. |
| `DJANGO_DEBUG` | No | Defaults to `1`. Set `0` for production. |

## Structure

```
manage.py
config/          settings, urls, wsgi/asgi
expenses/        models, serializers, views, filters, tests
  templates/index.html   the whole frontend (single file)
  management/commands/seed_demo.py
```

## Notes before you share it

- `DJANGO_DEBUG` defaults to on and `ALLOWED_HOSTS` is `["*"]`, which is convenient for a demo. Set `DJANGO_DEBUG=0`, a real `DJANGO_SECRET_KEY` and a proper `ALLOWED_HOSTS` before using it with real money data.
- Django admin lives at `/admin/` and is unstyled without `collectstatic`, because this project serves no static assets. The app itself does not depend on it.
- The demo account is public by design. Do not store real financial data in it.
