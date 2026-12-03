import pytest
import main
import json

from fastapi.testclient import TestClient


@pytest.fixture
def test_data_file(tmp_path, monkeypatch):
    test_file = tmp_path / "test_patients.json"

    test_file.write_text("[]")

    monkeypatch.setattr(main, "DATA_FILE", str(test_file))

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

    main.save_data(sample_data)

    assert main.load_data() == sample_data
    assert json.loads(test_data_file.read_text()) == sample_data