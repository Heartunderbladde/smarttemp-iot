from smarttemp import create_app


def test_demo_mode_seeds_history(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "DEMO_MODE": True,
            "START_BACKGROUND": False,
            "DATABASE_PATH": str(tmp_path / "demo.db"),
        }
    )
    store = app.extensions["store"]
    assert store.count_readings() >= 80
    snapshot = app.test_client().get("/api/snapshot").get_json()
    assert snapshot["system"]["demo"] is True
    assert snapshot["device"]["online"] is True
    assert len(snapshot["history"]["points"]) > 10
