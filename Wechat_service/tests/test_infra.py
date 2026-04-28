from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_connection_info() -> None:
    response = client.get("/api/v1/system/connections")

    assert response.status_code == 200
    payload = response.json()
    assert payload["mysql_driver"] == "mysql+pymysql"
    assert payload["redis_type"] == "Redis"
