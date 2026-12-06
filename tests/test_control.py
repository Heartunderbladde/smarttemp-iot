from smarttemp.services.control import decide


def test_cooling_when_temperature_exceeds_target():
    decision = decide(26.4, 24.0, hysteresis=0.5)
    assert decision.action == "cooling"
    assert decision.delta == 2.4
    assert "制冷" in decision.reason


def test_heating_when_temperature_below_target():
    decision = decide(21.0, 24.0)
    assert decision.action == "heating"
    assert decision.delta == -3.0


def test_idle_inside_hysteresis_band():
    assert decide(24.4, 24.0, 0.5).action == "idle"
    assert decide(23.6, 24.0, 0.5).action == "idle"
    # 边界值也保持待机，避免在阈值上反复启停
    assert decide(23.5, 24.0, 0.5).action == "idle"
    assert decide(24.5, 24.0, 0.5).action == "idle"


def test_unknown_without_data():
    assert decide(None, 24.0).action == "unknown"
    assert decide(24.0, None).action == "unknown"


def test_hysteresis_is_clamped_to_positive():
    decision = decide(24.0, 24.0, hysteresis=-3)
    assert decision.hysteresis == 0.1
    assert decision.action == "idle"
