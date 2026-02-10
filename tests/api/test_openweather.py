import pytest
import requests_mock
from datetime import datetime, timezone
from include.api.openweather import OpenWeatherAPI


@pytest.fixture
def api_client():
    return OpenWeatherAPI(api_key="test_key")


def test_fetch_weather_routes_to_onecall(api_client):
    """Test that a current/future date hits the 'onecall' endpoint."""
    execution_date = datetime.now(timezone.utc)
    lat, lon = 33.44, -94.04

    with requests_mock.Mocker() as m:
        # Mocking the One Call endpoint
        m.get(
            "https://api.openweathermap.org/data/3.0/onecall",
            json={"lat": lat, "lon": lon, "current": {}},
            status_code=200,
        )

        result = api_client.fetch_weather_data(lat, lon, execution_date)

        assert m.called
        assert "onecall" in m.request_history[0].url
        assert result["is_historical"] is False


def test_fetch_weather_routes_to_timemachine(api_client):
    """Test that a past date hits the 'timemachine' endpoint."""
    execution_date = datetime(2020, 1, 1, tzinfo=timezone.utc)
    lat, lon = 33.44, -94.04

    with requests_mock.Mocker() as m:
        m.get(
            "https://api.openweathermap.org/data/3.0/onecall/timemachine",
            json={"lat": lat, "lon": lon, "data": [{}]},
            status_code=200,
        )

        result = api_client.fetch_weather_data(lat, lon, execution_date)

        assert m.called
        assert "timemachine" in m.request_history[0].url
        assert "dt=" in m.request_history[0].url
        assert result["is_historical"] is True


def test_api_unauthorized_raises_exception(api_client):
    """Test that a 401 status raises the correct exception."""
    execution_date = datetime.now(timezone.utc)

    with requests_mock.Mocker() as m:
        m.get("https://api.openweathermap.org/data/3.0/onecall", status_code=401)

        with pytest.raises(Exception) as excinfo:
            api_client.fetch_weather_data(33.44, -94.04, execution_date)
            assert "Unauthorized" in str(excinfo.value)
