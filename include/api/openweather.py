import requests
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Optional
from include.helpers.utils import retry_request


logger = logging.getLogger("airflow.task")

class OpenWeatherAPI:
    def __init__(self, api_key: str, units: str = "imperial"):
        self.api_key = api_key
        self.units = units
        self.one_call_url = "https://api.openweathermap.org/data/3.0/onecall"
        self.time_machine_url = (
            "https://api.openweathermap.org/data/3.0/onecall/timemachine"
        )
        self.session = requests.Session()

    def fetch_weather_data(
        self, lat: float, lon: float, execution_date: datetime
    ) -> Dict[str, Any]:
        """
        Determines the correct endpoint based on execution_date vs current time.
        If execution_date is in the past, it uses the Time Machine API.
        If execution_date is now/future, it uses the One Call API.
        """
        now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) - timedelta(hours=1)
        logger.info(f"Execution Date: {execution_date}, Now: {now}")

        # Determine if this is a historical request
        is_historical = execution_date < now

        if is_historical:
            endpoint = self.time_machine_url
            params = {
                "lat": lat,
                "lon": lon,
                "dt": int(execution_date.timestamp()),
                "appid": self.api_key,
                "units": self.units,
            }
        else:
            endpoint = self.one_call_url
            params = {
                "lat": lat,
                "lon": lon,
                "appid": self.api_key,
                "units": self.units,
            }

        logger.info(f"Requesting data from: {endpoint} with params: {params}")

        response = retry_request(
            session_method=self.session.get, endpoint=endpoint, params=params
        )

        # Robust Error Handling
        if response.status_code == 401:
            raise Exception("Unauthorized: Check your API Key.")
        if response.status_code == 404:
            raise Exception(
                f"Resource not found for Lat: {lat}, Lon: {lon} at {execution_date}"
            )
        if response.status_code != 200:
            raise Exception(f"API Error {response.status_code}: {response.text}")

        data = response.json()

        # Inject metadata so the Transformer knows which schema to parse
        data["is_historical"] = is_historical
        return data
