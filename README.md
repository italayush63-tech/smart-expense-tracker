# Smart Expense Tracker

Full-stack expense tracker with a Django REST Framework API and a
simple HTML/JavaScript frontend.

## Features
- JWT authentication (register, login)
- Per-user expenses, categories and budgets
- Monthly summary with category breakdown
- Budget alerts (ok / warning / exceeded)
- Filter by date, category and amount; search, sorting, pagination
- Swagger API docs at /api/docs/
- Automated tests

## Tech Stack
Python, Django, Django REST Framework, SimpleJWT, django-filter,
drf-spectacular, HTML, CSS, JavaScript

## Run locally
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

App: http://127.0.0.1:8000/
API docs: http://127.0.0.1:8000/api/docs/

## Run tests
python manage.py test

## Live demo
https://smart-expense-tracker-hazel-psi.vercel.app/
