# Personal Expense Tracker

A secure, multi-user full-stack web application built with **Python** and **Django** to help users track daily income and expenses, manage categories, set monthly budgets, visualize financial trends, and export CSV/PDF reports.

## Key Features
- **User Authentication:** Secure registration, login, profile updates, and CSRF-protected POST logout with PBKDF2-SHA256 password hashing.
- **Income & Expense CRUD:** Add, edit, and delete transactions with server-side validation (`DecimalField` precision).
- **Search & Date Filtering:** Filter transaction history by keyword, transaction type, category, and date range.
- **Category Management:** Built-in categories (`Food`, `Shopping`, `Travel`, `Bills`, `Education`, `Healthcare`, `Other`, `Salary`) plus custom user categories.
- **Monthly Budgets & Alerts:** Set monthly spending limits with progress bars and 80%/100% overspend warnings.
- **Interactive Analytics Dashboard:** Monthly & yearly summaries, remaining balance calculation, and **Chart.js** visualizations (Bar & Doughnut charts).
- **CSV & PDF Export:** Generate downloadable transaction reports in CSV and styled PDF (ReportLab) formats.
- **User Data Isolation:** Every query is scoped strictly to `request.user`.

## Tech Stack
- **Backend:** Python 3.12, Django 6.1
- **Frontend:** HTML5, CSS3, Bootstrap 5, Bootstrap Icons, JavaScript, Chart.js
- **Database:** SQLite (local development) / PostgreSQL (production via `DATABASE_URL`)
- **PDF & Static Serving:** ReportLab, WhiteNoise, Gunicorn

## Project Structure
```text
personal-expense-tracker/
├── config/                 # Django settings, root URLs, WSGI
├── tracker/
│   ├── models.py           # Category, Transaction, Budget models
│   ├── forms.py            # Input validation & Bootstrap form mixin
│   ├── middleware.py       # Database failure handler
│   ├── services/           # Analytics calculations & CSV/PDF exports
│   ├── views/              # Auth, dashboard, CRUD, budget & report views
│   ├── templates/          # Bootstrap 5 HTML templates & 404/500 pages
│   ├── static/             # Custom CSS & Chart.js helpers
│   └── tests/              # Automated Django TestCase suite (12 tests)
├── .env.example
├── build.sh
├── Procfile
└── requirements.txt
```

## Local Setup Instructions
1. **Clone the repository:**
   ```bash
   git clone https://github.com/<your-username>/personal-expense-tracker.git
   cd personal-expense-tracker
   ```
2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   ```
3. **Install dependencies:**
   ```bash
   python -m pip install -r requirements.txt
   ```
4. **Configure environment variables:**
   Copy `.env.example` to `.env` and set your `SECRET_KEY`.
5. **Run migrations & start the server:**
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```
   Open `http://127.0.0.1:8000/`.

## Running Tests
```bash
python manage.py test tracker.tests.test_app -v 2
```