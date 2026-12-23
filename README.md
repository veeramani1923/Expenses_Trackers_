# Expense Tracker (React + FastAPI + SQLite)

## Run the backend
    cd backend
    python -m venv venv
    venv\Scripts\activate
    python -m pip install -r requirements.txt
    python -m uvicorn main:app --reload
API docs: http://127.0.0.1:8000/docs

## Run the frontend (second terminal)
    cd frontend
    npm install
    npm run dev
Open http://localhost:5173

## Answers (write in your own words)
a) What happens from clicking Save to the row being stored?

b) What is CORS and why was it needed?

c) Difference between the Pydantic model and the SQLAlchemy model?
