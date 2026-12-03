import json

import pytest
from fastapi.testclient import TestClient

import main
import services.patient_service as patient_service


@pytest.fixture
def test_data_file(tmp_path, monkeypatch):
    test_file = tmp_path / "test_patients.json"
    test_file.write_text("[]")

    monkeypatch.setattr(
        patient_service,
        "DATA_FILE",
        str(test_file)
    )

    return test_file

@pytest.fixture
def client(test_data_file):
    return TestClient(main.app)

def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Patient Management System API"
    }


def test_about(client):
    response = client.get("/about")

    assert response.status_code == 200
    assert response.json() == {
        "message": "A fully functional API to manage patient records"
    }
    
    
def test_save_and_load_data(test_data_file):
    sample_data = [
        {
            "patient_id": "test-123",
            "name": "Test Patient"
        }
    ]

    patient_service.save_data(sample_data)
    assert patient_service.load_data() == sample_data
    assert json.loads(test_data_file.read_text()) == sample_data
    
    

def test_create_patient(client):
    patient_data = {
        "name": "Test Patient",
        "age": 30,
        "gender": "male",
        "blood_group": "O+",
        "medical_condition": "Diabetes",
        "date_of_admission": "2026-12-01",
        "doctor": "Dr. Test",
        "hospital": "Test Hospital",
        "insurance_provider": "Test Insurance",
        "billing_amount": 15000.0,
        "room_number": 101,
        "admission_type": "Emergency",
        "discharge_date": "2026-12-05",
        "medication": "Medication A",
        "test_results": "Normal"
    }

    response = client.post("/create", json=patient_data)

    assert response.status_code == 201

    response_data = response.json()

    assert response_data["message"] == "Patient created successfully"
    assert response_data["patient"]["name"] == "Test Patient"
    assert response_data["patient"]["age"] == 30
    assert "patient_id" in response_data["patient"]
    assert response_data["patient"]["hospital_stay_days"] == 4
    assert response_data["patient"]["billing_category"] == "Medium"
    assert response_data["patient"]["billing_quality_flag"] == "normal"


def test_create_patient_invalid_age(client):
    patient_data = {
        "name": "Test Patient",
        "age": 150,
        "gender": "male",
        "blood_group": "O+",
        "medical_condition": "Diabetes",
        "date_of_admission": "2026-12-01",
        "doctor": "Dr. Test",
        "hospital": "Test Hospital",
        "insurance_provider": "Test Insurance",
        "billing_amount": 15000.0,
        "room_number": 101,
        "admission_type": "Emergency",
        "discharge_date": "2026-12-05",
        "medication": "Medication A",
        "test_results": "Normal"
    }

    response = client.post("/create", json=patient_data)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "age"]
    assert response.json()["detail"][0]["type"] == "less_than"
    
    
def test_create_patient_duplicate_id(client):
    patient_data = {
        "patient_id": "123e4567-e89b-12d3-a456-426614174000",
        "name": "Test Patient",
        "age": 30,
        "gender": "male",
        "blood_group": "O+",
        "medical_condition": "Diabetes",
        "date_of_admission": "2026-12-01",
        "doctor": "Dr. Test",
        "hospital": "Test Hospital",
        "insurance_provider": "Test Insurance",
        "billing_amount": 15000.0,
        "room_number": 101,
        "admission_type": "Emergency",
        "discharge_date": "2026-12-05",
        "medication": "Medication A",
        "test_results": "Normal"
    }

    first_response = client.post("/create", json=patient_data)
    second_response = client.post("/create", json=patient_data)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "Patient ID already exists"