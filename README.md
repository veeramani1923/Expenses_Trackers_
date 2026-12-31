# Expense Tracker (React + FastAPI + SQLite)

## Features
- Register, login, server-side logout
- Add, edit, delete expenses
- Search, sorting, pagination
- Monthly budgets (OK / WARNING / EXCEEDED)
- CSV export

## Run the backend
    cd backend
    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt
    copy .env.example .env
    python -m uvicorn main:app --reload

Set your own SECRET_KEY in `.env`.

API docs: http://127.0.0.1:8000/docs

## Run the frontend (second terminal)
    cd frontend
    npm install
    npm run dev

Open http://localhost:5173

## Run the tests
    cd backend
    python -m pytest -v

## Backend structure
routes → services → repositories → database

## Task 3 answers
a) What happens from clicking Save to the row being stored?
I click Save. React sends the data to the backend.
The backend checks the data and saves it in the database.
Then the list shows the new expense.

b) What is CORS and why was it needed?
The browser blocks a different address by default.
React is on port 5173 and the backend is on port 8000.
CORS allows React to talk to the backend.

c) Difference between the Pydantic model and the SQLAlchemy model?
Pydantic checks the data.
SQLAlchemy makes the database table.
## Task 4 answers
1. Why do we separate routes, services and repositories?
Each folder has one job. Routes take the request. Services check the rules. Repositories use the database. So the code is easy to change.
2. Why is pagination done in the database and not in React?
We take only 10 rows, not all rows. So it is fast
3. How does the server know that a token was logged out?
Each token has an id in the database. Logout marks it as revoked. Then the server does not allow that token.
4. Which rule was the hardest to implement, and how did you solve it?
Budget warning was hard for me. The expense must save even if it crosses the limit. So I save first, then check the budget and show a warning.

## Redis caching and budget email job

1. Create a free database on Redis Cloud.
2. In `backend`, copy `.env.example` to `.env` and set `REDIS_URL` and the email settings.
3. Install: `pip install redis celery aiosmtpd python-dotenv`

Run these from the `backend` folder, each in its own terminal with the venv activated:

- Mail server: `python -m aiosmtpd -n -l localhost:8025`
- Celery worker (Windows): `celery -A celery_app worker --pool=solo --loglevel=info`
- API: `python -m uvicorn main:app --reload`