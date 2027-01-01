from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import models
from database import Base, engine
from routes import auth_routes, budget_routes, expense_routes

Base.metadata.create_all(bind=engine)   # creates the table if missing

app = FastAPI(title="Expense Tracker")
@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    errors = [{"loc": e["loc"], "msg": e["msg"], "type": e["type"]} for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": errors})

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(expense_routes.router)
app.include_router(budget_routes.router)
