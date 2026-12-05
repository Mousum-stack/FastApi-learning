from datetime import date
from uuid import UUID

from sqlalchemy import String, Integer, Float, Date, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from database.connection import Base


class Patient(Base):
    __tablename__ = "patients"

    # Internal database primary key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    # External patient identifier
    patient_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        unique=True,
        index=True
    )

    name: Mapped[str] = mapped_column(String(100))
    age: Mapped[int] = mapped_column(Integer)
    gender: Mapped[str] = mapped_column(String(20))
    blood_group: Mapped[str] = mapped_column(String(5))
    medical_condition: Mapped[str] = mapped_column(String(100))
    date_of_admission: Mapped[date] = mapped_column(Date)
    doctor: Mapped[str] = mapped_column(String(100))
    hospital: Mapped[str] = mapped_column(String(150))
    insurance_provider: Mapped[str] = mapped_column(String(100))
    billing_amount: Mapped[float] = mapped_column(Float)
    room_number: Mapped[int] = mapped_column(Integer)
    admission_type: Mapped[str] = mapped_column(String(30))
    discharge_date: Mapped[date] = mapped_column(Date)
    medication: Mapped[str] = mapped_column(String(100))
    test_results: Mapped[str] = mapped_column(String(30))