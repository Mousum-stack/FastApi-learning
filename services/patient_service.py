import json
from uuid import uuid4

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