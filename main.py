
from fastapi import FastAPI, Path, HTTPException, Query
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, computed_field
from datetime import date
from typing import Annotated, Literal
import json


app = FastAPI(
    title="Patient Management API",
    description="An API to manage patient records",
    version="1.0.0"
)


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


# --------------------------------------------------
# 3. DATA HANDLING FUNCTIONS
# --------------------------------------------------

DATA_FILE = "healthcare_dataset_migrated.json"


def load_data():
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


def normalize_gender(data):
    """Normalize gender values without changing other patient data."""
    for patient in data:
        gender = patient.get("gender")

        if isinstance(gender, str):
            patient["gender"] = gender.lower()

    return data


def add_patient_ids():
    data = load_data()

    for patient in data:
        if "patient_id" not in patient:
            patient["patient_id"] = str(uuid4())

    save_data(data)


# --------------------------------------------------
# 4. HOME AND INFORMATION ENDPOINTS
# --------------------------------------------------

@app.get("/")
def hello():
    return {"message": "Patient Management System API"}


@app.get("/about")
def about():
    return {
        "message": "A fully functional API to manage patient records"
    }


@app.get("/view")
def view():
    return load_data()


# --------------------------------------------------
# 5. SEARCH PATIENTS
# --------------------------------------------------

@app.get("/patients/search")
def search_patients(
    name: str | None = Query(default=None),
    medical_condition: str | None = Query(default=None)
):

    data = load_data()

    if name is None and medical_condition is None:
        return data

    filtered_patients = [
        patient for patient in data
        if (
            name is None
            or name.lower() in patient.get("name", "").lower()
        )
        and (
            medical_condition is None
            or medical_condition.lower()
            in patient.get("medical_condition", "").lower()
        )
    ]

    return filtered_patients


# --------------------------------------------------
# 6. SORT PATIENTS
# --------------------------------------------------

@app.get("/sort")
def sort_patients(
    sort_by: str = Query(
        ...,
        description="Field to sort by: age, billing_amount, room_number"
    ),
    order: str = Query(default="asc")
):

    valid_fields = ["age", "billing_amount", "room_number"]

    if sort_by not in valid_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid field. Choose from {valid_fields}"
        )

    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid order. Choose asc or desc"
        )

    data = load_data()

    sorted_data = sorted(
        data,
        key=lambda patient: patient.get(sort_by, 0),
        reverse=(order == "desc")
    )

    return sorted_data


# --------------------------------------------------
# 7. CREATE PATIENT
# --------------------------------------------------

@app.post("/create", status_code=201)
def create_patient(patient: Patient):

    data = load_data()

    if any(
        existing_patient.get("patient_id") == str(patient.patient_id)
        for existing_patient in data
    ):
        raise HTTPException(
            status_code=409,
            detail="Patient ID already exists"
        )

    new_patient = patient.model_dump(mode="json")

    data.append(new_patient)

    save_data(data)

    return {
        "message": "Patient created successfully",
        "patient": new_patient
    }


# --------------------------------------------------
# 8. UPDATE PATIENT
# --------------------------------------------------

@app.put("/edit/{patient_id}")
def update_patient(
    patient_id: UUID,
    patient_update: PatientUpdate
):

    data = load_data()

    for patient in data:

        if patient.get("patient_id") == str(patient_id):

            update_data = patient_update.model_dump(
                exclude_unset=True,
                exclude_none=True
            )

            patient.update(update_data)

            updated_patient = Patient(**patient)

            updated_record = updated_patient.model_dump(mode="json")

            patient.update(updated_record)

            save_data(data)

            return {
                "message": "Patient updated successfully",
                "patient": patient
            }

    raise HTTPException(
        status_code=404,
        detail="Patient not found"
    )


# --------------------------------------------------
# 9. DELETE PATIENT
# --------------------------------------------------

@app.delete("/delete/{patient_id}")
def delete_patient(patient_id: UUID):

    data = load_data()

    for index, patient in enumerate(data):

        if patient.get("patient_id") == str(patient_id):

            deleted_patient = data.pop(index)

            save_data(data)

            return {
                "message": "Patient deleted successfully",
                "patient": deleted_patient
            }

    raise HTTPException(
        status_code=404,
        detail="Patient not found"
    )


# --------------------------------------------------
# 10. GET PATIENT BY UUID
# --------------------------------------------------

@app.get("/patient/{patient_id}")
def get_patient(patient_id: UUID):

    data = load_data()

    for patient in data:

        if patient.get("patient_id") == str(patient_id):
            return patient

    raise HTTPException(
        status_code=404,
        detail="Patient not found"
    )


# --------------------------------------------------
# 11. GET PATIENTS BY MEDICAL CONDITION
# --------------------------------------------------

@app.get("/patients/condition/{medical_condition}")
def get_patient_by_condition(
    medical_condition: str = Path(
        ...,
        description="Medical condition",
        examples=["Cancer"]
    )
):

    data = load_data()

    filtered_patients = [
        patient for patient in data
        if medical_condition.lower()
        in patient.get("medical_condition", "").lower()
    ]

    if not filtered_patients:
        raise HTTPException(
            status_code=404,
            detail="No patients found for this medical condition"
        )

    return filtered_patients
