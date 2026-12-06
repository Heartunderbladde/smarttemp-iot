import json

import pytest

from smarttemp import create_app


def test_index_and_security_headers(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "SmartTemp" in response.get_data(as_text=True)
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert "script-src 'self'" in response.headers["Content-Security-Policy"]


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.get_json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"


def test_empty_snapshot_shape(client):
    response = client.get("/api/snapshot")
    assert response.status_code == 200
    body = response.get_json()
    assert body["current"] is None
    assert body["target"]["value"] == 24.0
    assert body["history"]["points"] == []
    assert body["device"]["online"] is False


def test_telemetry_creates_reading_and_snapshot(client, store):
    response = client.post(
        "/api/telemetry",
        json={"temperature": 26.4, "humidity": 58, "device_id": "esp32-test"},
    )
    assert response.status_code == 201
    assert response.get_json()["reading_id"] > 0
    assert store.count_readings() == 1

    snapshot = client.get("/api/snapshot").get_json()
    assert snapshot["current"]["temperature"] == 26.4
    assert snapshot["current"]["source"] == "http"
    assert snapshot["control"]["action"] == "cooling"
    assert snapshot["device"]["id"] == "esp32-test"


def test_telemetry_validation_error(client):
    response = client.post("/api/telemetry", json={"temperature": 200, "humidity": 50})
    assert response.status_code == 422
    assert response.get_json()["error"]["code"] == "validation_error"


def test_set_target_and_event(client, store):
    response = client.post("/api/target", json={"target_temperature": 22})
    assert response.status_code == 200
    body = response.get_json()
    assert body["ok"] is True
    assert body["target"] == 22.0
    assert body["published"] is False
    assert body["snapshot"]["target"]["value"] == 22.0
    assert store.get_target() == 22.0

    events = client.get("/api/events").get_json()["events"]
    assert events[0]["code"] == "target_changed"


@pytest.mark.parametrize("value", [-1, 0, 4.9, 40.1, 100, "abc", None])
def test_set_target_rejects_invalid(client, value):
    response = client.post("/api/target", json={"target_temperature": value})
    assert response.status_code == 422


def test_history_and_range_validation(client, store):
    client.post("/api/telemetry", json={"temperature": 25, "humidity": 50})
    history = client.get("/api/history?hours=6").get_json()
    assert history["hours"] == 6
    assert history["count"] == 1
    assert "avg_temperature" in history["stats"]

    bad = client.get("/api/history?hours=2")
    assert bad.status_code == 422
    assert client.get("/api/history?hours=1&limit=abc").status_code == 422
    assert client.get("/api/events?limit=-1").status_code == 422


def test_csv_export_has_bom_and_rows(client):
    client.post("/api/telemetry", json={"temperature": 25.2, "humidity": 51})
    response = client.get("/api/readings.csv?hours=1")
    assert response.status_code == 200
    assert "text/csv" in response.headers["Content-Type"]
    payload = response.get_data()
    assert payload.startswith(b"\xef\xbb\xbf")
    assert "温度" in payload.decode("utf-8")
    assert "25.2" in payload.decode("utf-8")


def test_control_token_protects_writes(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "DEMO_MODE": False,
            "START_BACKGROUND": False,
            "DATABASE_PATH": str(tmp_path / "secure.db"),
            "CONTROL_TOKEN": "secret-token",
        }
    )
    client = app.test_client()
    assert client.post("/api/target", json={"target_temperature": 22}).status_code == 401
    assert (
        client.post(
            "/api/target",
            json={"target_temperature": 22},
            headers={"X-Control-Token": "secret-token"},
        ).status_code
        == 200
    )
    assert client.get("/api/snapshot").status_code == 200


def test_sse_stream_emits_initial_snapshot(client):
    response = client.get("/api/stream?hours=1", buffered=False)
    assert response.status_code == 200
    assert response.mimetype == "text/event-stream"
    chunks = [next(response.response).decode("utf-8") for _ in range(2)]
    response.close()
    assert chunks[0].startswith("retry: ")
    data_chunk = next(chunk for chunk in chunks if chunk.startswith("data: "))
    payload = json.loads(data_chunk.removeprefix("data: ").strip())
    assert "system" in payload
