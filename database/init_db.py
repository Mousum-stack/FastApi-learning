from database.connection import engine, Base
from models.patient_db import Patient


def drop_tables():
    Base.metadata.drop_all(bind=engine)


def create_tables():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    drop_tables()
    create_tables()
    print("Database tables recreated successfully!")