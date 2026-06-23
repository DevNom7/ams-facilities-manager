from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

load_dotenv()

# Reads from .env - to switch databases just change DATABASE_URL there, nothing else changes
DATABASE_URL = os.getenv("DATABASE_URL")

# The actual connection to the database
engine = create_engine(
    DATABASE_URL,
    # SQLite needs this because FastAPI handles multiple requests at once
    # MS SQL and MySQL don't need this line
    connect_args={"check_same_thread": False}
)

# Each request to the app gets its own database session
# autocommit=False means nothing saves until I call db.commit()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# All my models inherit from Base - that's how SQLAlchemy knows to create their tables
Base = declarative_base()

# Opens a database session for each route that needs it, closes it when done
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
