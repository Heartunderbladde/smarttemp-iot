from smarttemp.services.trend import analyze_trend


def make_points(start, step, values, now):
    count = len(values)
    return [
        {"ts": now - (count - index) * step, "temperature": value}
        for index, value in enumerate(values)
    ]


def test_insufficient_data():
    result = analyze_trend([], 24.0, now=1000)
    assert result["direction"] == "unknown"
    assert result["eta_minutes"] is None


def test_rising_trend_and_eta():
    now = 10_000.0
    values = [22.0 + index * 0.4 for index in range(12)]
    result = analyze_trend(make_points(0, 60, values, now), 30.0, now)
    assert result["direction"] == "rising"
    assert result["slope_per_min"] > 0.2
    assert result["eta_minutes"] is not None
    assert result["confidence"] > 0


def test_falling_trend_toward_target():
    now = 10_000.0
    values = [30.0 - index * 0.5 for index in range(10)]
    result = analyze_trend(make_points(0, 60, values, now), 24.0, now)
    assert result["direction"] == "falling"
    assert result["eta_minutes"] is not None


def test_stable_trend():
    now = 10_000.0
    values = [24.0 + (0.001 if index % 2 else -0.001) for index in range(10)]
    result = analyze_trend(make_points(0, 60, values, now), 24.0, now)
    assert result["direction"] == "stable"
    assert result["eta_minutes"] is None
