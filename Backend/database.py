from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DATABASE_URL = "sqlite:///amber.db"
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

Local_Session = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=engine
)

class Base(DeclarativeBase):
    pass

def get_db():
    db = Local_Session()
    try:
        yield db
    finally:
        db.close() 



