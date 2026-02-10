import pytest
from datetime import datetime, timezone
from include.processing.transformer import WeatherTransformer


@pytest.fixture
def forecast_payload():
    return {
        "is_historical": True,
        "lat": 52.2297,
        "lon": 21.0122,
        "timezone": "Europe/Warsaw",
        "timezone_offset": 3600,
        "data": [
            {
                "dt": 1645888976,
                "sunrise": 1645853361,
                "sunset": 1645891727,
                "temp": 279.13,
                "feels_like": 276.44,
                "pressure": 1029,
                "humidity": 64,
                "dew_point": 272.88,
                "uvi": 0.06,
                "clouds": 0,
                "visibility": 10000,
                "wind_speed": 3.6,
                "wind_deg": 340,
                "weather": [
                    {
                        "id": 800,
                        "main": "Clear",
                        "description": "clear sky",
                        "icon": "01d",
                    }
                ],
            }
        ],
    }


def test_location_id_is_consistent():
    """Verify SHA-256 hash is consistent."""
    from include.processing.transformer import generate_location_id

    hash1 = generate_location_id(33.44, -94.04)
    hash2 = generate_location_id(33.44, -94.04)

    assert hash1 == hash2
    assert isinstance(hash1, str)
    assert len(hash1) == 64


def test_current_weather_handles_missing_rain(forecast_payload):
    """confirm transformer default to 0 for missing rain/snow fields."""
    ingested_at = datetime.now(timezone.utc)
    transformer = WeatherTransformer(forecast_payload, ingested_at=ingested_at)

    data = transformer.get_current_weather_data()

    assert len(data) == 1
    assert data[0]["rain_1h"] == 0  # Default value check
    assert data[0]["snow_1h"] == 0
    assert data[0]["temp"] == 279.13


def test_weather_types_extraction(forecast_payload):
    """Verify unique weather codes are extracted for the lookup table."""
    transformer = WeatherTransformer(forecast_payload, ingested_at=datetime.now())
    types = transformer.get_weather_types_data()

    assert len(types) == 1
    assert types[0]["weather_type_id"] == 800
    assert types[0]["main_category"] == "Clear"
