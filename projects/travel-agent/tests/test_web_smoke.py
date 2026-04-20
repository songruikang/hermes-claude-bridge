from fastapi.testclient import TestClient

from app.main import app


def test_home_page_loads():
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert "Travel Agent MVP" in response.text
    assert "Run Demo" in response.text
