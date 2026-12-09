# Lost and Found Management System (Django)

A simple, functional Django web application for recording, tracking, and managing lost and found items using Django, SQLite, Bootstrap 5, and vanilla JavaScript (`fetch`).

## Features

- **Database Models (`Category` and `FoundItem`)**: Related via `ForeignKey` with `Unclaimed` and `Claimed` statuses and pre-seeded default categories.
- **User Authentication**: Login, logout, and `@login_required` protected routes, plus Django Admin roles and permissions.
- **CRUD Operations**: Create, view, update, and delete found item records with server-side form validation and CSRF protection.
- **Dashboard**: Displays Total Items, Unclaimed Items, and Claimed Items counts alongside category breakdown.
- **JSON API & Fetch AJAX**:
  - `GET /api/items/` — List found items (supports optional `?q=`, `?category=`, `?status=` filters)
  - `POST /api/items/` — Create a new found item via JSON
  - `POST /api/items/<id>/claim/` — Mark an item as `Claimed` without reloading the page

## Setup Instructions

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Apply database migrations (also seeds default categories):
   ```bash
   python manage.py migrate
   ```
3. Create a superuser (if needed):
   ```bash
   python manage.py createsuperuser
   ```
4. Run the development server:
   ```bash
   python manage.py runserver
   ```
5. Open `http://127.0.0.1:8000/` in your browser.

## Contributors

- Erin
- Yasnie
