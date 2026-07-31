from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Fraud Detection API is Running"}


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200

    body = response.json()
    assert body["status"] == "ok"
    assert body["model_loaded"] is True


def test_version_endpoint():
    response = client.get("/version")

    assert response.status_code == 200
    assert "app_name" in response.json()
    assert "version" in response.json()


def test_predict_valid_transaction():
    payload = {
        "step": 10,
        "amount": 5000,
        "type": "TRANSFER",
        "oldbalanceOrg": 10000,
        "newbalanceOrig": 5000,
        "oldbalanceDest": 0,
        "newbalanceDest": 5000
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 200

    body = response.json()
    assert "fraud_probability" in body
    assert "threshold" in body
    assert body["prediction"] in ("Fraud", "Not Fraud")


def test_predict_invalid_transaction_type():
    payload = {
        "step": 10,
        "amount": 5000,
        "type": "NOT_A_REAL_TYPE",
        "oldbalanceOrg": 10000,
        "newbalanceOrig": 5000,
        "oldbalanceDest": 0,
        "newbalanceDest": 5000
    }

    response = client.post("/predict", json=payload)

    # Rejected by pydantic enum validation before reaching the model
    assert response.status_code == 422


def test_predict_missing_field():
    payload = {
        "step": 10,
        "amount": 5000,
        "type": "TRANSFER"
        # remaining balance fields intentionally omitted
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 422


def test_predict_negative_amount_rejected():
    payload = {
        "step": 10,
        "amount": -100,
        "type": "TRANSFER",
        "oldbalanceOrg": 10000,
        "newbalanceOrig": 5000,
        "oldbalanceDest": 0,
        "newbalanceDest": 5000
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 422
