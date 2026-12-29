from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import models
from database import Base, engine
from routes import auth_routes, budget_routes, expense_routes

Base.metadata.create_all(bind=engine)   # creates the table if missing

app = FastAPI(title="Expense Tracker")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(expense_routes.router)
app.include_router(budget_routes.router)
