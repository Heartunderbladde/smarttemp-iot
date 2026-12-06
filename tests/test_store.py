import time

from smarttemp.services.simulator import ThermalSimulator


def test_store_reading_roundtrip(store):
    row = store.add_reading(26.4, 58.0, device_id="test-device", source="test")
    assert row["id"] > 0
    latest = store.latest_reading()
    assert latest["temperature"] == 26.4
    assert latest["humidity"] == 58.0
    assert latest["device_id"] == "test-device"


def test_store_target_and_commands(store):
    store.set_target(22.5, source="test", request_id="abc", published=True)
    assert store.get_target() == 22.5
    command = store.last_command()
    assert command["target_temperature"] == 22.5
    assert command["source"] == "test"
    assert command["request_id"] == "abc"
    assert command["published"] == 1


def test_store_events(store):
    store.add_event("warning", "sensor_drift", "检测到漂移", {"delta": 1.2})
    events = store.recent_events(5)
    assert events[0]["message"] == "检测到漂移"
    assert events[0]["level"] == "warning"


def test_readings_window_covers_full_range_and_downsamples(store):
    now = time.time()
    for index in range(600):
        store.add_reading(
            20 + index / 100,
            50,
            ts=now - 3600 + index * 6,
            source="test",
        )
    points = store.readings_window(now - 3600, now, limit=60)
    assert 10 <= len(points) <= 61
    assert points[0]["ts"] <= now - 3300
    assert points[-1]["ts"] >= now - 120


def test_readings_window_empty(store):
    assert store.readings_window(time.time() - 3600, time.time(), 60) == []


def test_simulator_reacts_to_lower_target(store):
    simulator = ThermalSimulator(store, interval=1, seed=7, ambient=29.0)
    simulator.temperature = 27.0
    store.set_target(18.0)
    for _ in range(20):
        simulator.step()
    latest = store.latest_reading()
    assert latest["temperature"] < 27.0
    assert latest["source"] == "demo"
