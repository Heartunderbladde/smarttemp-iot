from __future__ import annotations

import pytest

from smarttemp import create_app


@pytest.fixture()
def app(tmp_path):
    application = create_app(
        {
            "TESTING": True,
            "DEMO_MODE": False,
            "START_BACKGROUND": False,
            "DATABASE_PATH": str(tmp_path / "test.db"),
            "TARGET_DEFAULT": 24.0,
            "CONTROL_HYSTERESIS": 0.5,
            "STALE_AFTER": 20,
            "CONTROL_TOKEN": "",
        }
    )
    yield application


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def store(app):
    return app.extensions["store"]
