from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# app.db is always created inside the backend folder
DB_FILE = Path(__file__).parent / "app.db"
# check_same_thread=False: FastAPI may use the connection from another thread
engine = create_engine(f"sqlite:///{DB_FILE}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db      # the endpoint uses the session here
    finally:
        db.close()    # always closed after the request
