from datetime import date
from typing import Annotated, Literal
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, computed_field


# --------------------------------------------------
# 1. PATIENT MODEL
# --------------------------------------------------

class Patient(BaseModel):

    patient_id: UUID = Field(default_factory=uuid4)

    name: Annotated[
        str,
        Field(..., description="Patient Name", examples=["Raj"])
    ]

    age: Annotated[
        int,
        Field(..., description="Age should be greater than 0 and less than 120",
              gt=0, lt=120)
    ]

    gender: Literal["male", "female", "others"]

    blood_group: Literal[
        "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"
    ]

    medical_condition: str
    date_of_admission: date
    doctor: str
    hospital: str
    insurance_provider: str

    # Negative values are accepted but flagged.
    billing_amount: float

    room_number: Annotated[int, Field(..., gt=0)]

    admission_type: Literal["Emergency", "Urgent", "Elective"]

    discharge_date: date
    medication: str

    test_results: Literal["Normal", "Abnormal", "Inconclusive"]

    # Computed fields

    @computed_field
    @property
    def hospital_stay_days(self) -> int:
        return (self.discharge_date - self.date_of_admission).days

    @computed_field
    @property
    def billing_category(self) -> str:
        if self.billing_amount < 2000:
            return "Low"
        elif self.billing_amount <= 40000:
            return "Medium"
        return "High"

    @computed_field
    @property
    def billing_quality_flag(self) -> str:
        if self.billing_amount < 0:
            return "negative_billing_amount"
        return "normal"


# --------------------------------------------------
# 2. PATIENT UPDATE MODEL
# --------------------------------------------------

class PatientUpdate(BaseModel):

    name: str | None = None

    age: Annotated[
        int | None,
        Field(default=None, gt=0, lt=120)
    ]

    gender: Literal["male", "female", "others"] | None = None

    blood_group: Literal[
        "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"
    ] | None = None

    medical_condition: str | None = None
    date_of_admission: date | None = None
    doctor: str | None = None
    hospital: str | None = None
    insurance_provider: str | None = None

    billing_amount: float | None = None

    room_number: Annotated[
        int | None,
        Field(default=None, gt=0)
    ]

    admission_type: Literal[
        "Emergency", "Urgent", "Elective"
    ] | None = None

    discharge_date: date | None = None
    medication: str | None = None

    test_results: Literal[
        "Normal", "Abnormal", "Inconclusive"
    ] | None = None

