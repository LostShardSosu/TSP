import os
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

URL = os.getenv("DATABASE_URL", "postgresql://postgres:1@localhost:5432/ribalochka")

engine = create_engine(URL)

factory_sesion = sessionmaker(bind=engine)
SessionLocal = factory_sesion 

def get_db():
    db = factory_sesion()
    try:
        yield db
    finally:
        db.close()