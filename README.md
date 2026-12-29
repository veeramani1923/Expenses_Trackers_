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

b) What is CORS and why was it needed?

c) Difference between the Pydantic model and the SQLAlchemy model?

## Task 4 answers
1. Why do we separate routes, services and repositories?

2. Why is pagination done in the database and not in React?

3. How does the server know that a token was logged out?

4. Which rule was the hardest to implement, and how did you solve it?