import json
from collections import Counter

def load_data():
    with open('healthcare_dataset.json', 'r') as f:
        data = json.load(f)
    return data

def save_data(data, filename):
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)

KEY_MAPPING = {
    "Name": "name",
    "Age": "age",
    "Gender": "gender",
    "Blood Type": "blood_group",
    "Medical Condition": "medical_condition",
    "Date of Admission": "date_of_admission",
    "Doctor": "doctor",
    "Hospital": "hospital",
    "Insurance Provider": "insurance_provider",
    "Billing Amount": "billing_amount",
    "Room Number": "room_number",
    "Admission Type": "admission_type",
    "Discharge Date": "discharge_date",
    "Medication": "medication",
    "Test Results": "test_results"
}

data = load_data()
for patient in data:
    for old_key, new_key in KEY_MAPPING.items():
        if old_key in patient:
            patient[new_key] = patient.pop(old_key)

#normalize gender
def normalize_gender(data):
    for patient in data:
        gender = patient.get("gender")

        if isinstance(gender, str):
            patient["gender"] = gender.strip().lower()

    return data
data = normalize_gender(data)
gender_counts = Counter(
    patient.get("gender") for patient in data
)

print("Gender distribution:", gender_counts)



# Validate migration
assert len(data) == 55503

for patient in data:
    assert "name" in patient
    assert "medical_condition" in patient

    for old_key in KEY_MAPPING:
        assert old_key not in patient

print("Migration validation passed!")

save_data(data, "healthcare_dataset_normalized.json")
