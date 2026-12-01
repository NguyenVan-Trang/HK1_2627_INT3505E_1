from app import app


def test_healthz():
    client = app.test_client()

    response = client.get("/healthz")

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "healthy"


def test_home():
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200