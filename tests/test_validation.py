import math
import time

import pytest

from smarttemp.services.validation import ValidationError, parse_reading, parse_target


def test_valid_reading_defaults():
    now = 1_700_000_000.0
    result = parse_reading({"temperature": 26.44, "humidity": 58.2}, now=now)
    assert result["temperature"] == 26.44
    assert result["humidity"] == 58.2
    assert result["device_id"] == "esp32-01"
    assert result["ts"] == now


def test_reading_rejects_out_of_range_and_nan():
    with pytest.raises(ValidationError):
        parse_reading({"temperature": 99, "humidity": 50})
    with pytest.raises(ValidationError):
        parse_reading({"temperature": 25, "humidity": 101})
    with pytest.raises(ValidationError):
        parse_reading({"temperature": math.nan, "humidity": 50})
    with pytest.raises(ValidationError):
        parse_reading({"temperature": True, "humidity": 50})


def test_reading_rejects_bad_timestamp_and_device_id():
    now = time.time()
    with pytest.raises(ValidationError):
        parse_reading({"temperature": 25, "humidity": 50, "ts": now + 9999})
    with pytest.raises(ValidationError):
        parse_reading({"temperature": 25, "humidity": 50, "device_id": "x" * 65})


def test_target_range_and_rounding():
    assert parse_target({"target_temperature": 22.04}) == 22.0
    assert parse_target(18.26) == 18.3
    with pytest.raises(ValidationError):
        parse_target({"target_temperature": 4})
    with pytest.raises(ValidationError):
        parse_target({"target_temperature": 41})
    with pytest.raises(ValidationError):
        parse_target({})
