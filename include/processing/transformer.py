import pandas as pd
import logging
import numpy as np
import hashlib
from typing import Dict, Any, List
from datetime import datetime


logger = logging.getLogger("airflow.task")

def generate_location_id(lat: float, lon: float) -> str:
    """Generate a unique identifier for location based on the coordinates."""
    coord_string = f"{round(float(lat), 6)}|{round(float(lon), 6)}"
    return hashlib.sha256(coord_string.encode()).hexdigest()


class WeatherTransformer:
    def __init__(self, raw_data: Dict[str, Any], ingested_at: datetime):
        self.raw_data = raw_data
        self.location_id = generate_location_id(raw_data["lat"], raw_data["lon"])
        self.is_historical = raw_data.get("is_historical", False)
        self.ingested_at = ingested_at
        logger.info(f"Initialized WeatherTransformer for location {self.location_id}")

    def _to_dt(self, val):
        if val is None:
            return None

        if isinstance(val, pd.Series):
            return pd.to_datetime(val, unit="s", utc=True).dt.strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            )

        return pd.to_datetime(val, unit="s", utc=True).isoformat()

    def get_locations_data(self) -> List[Dict]:
        return [
            {
                "location_id": self.location_id,
                "latitude": self.raw_data.get("lat"),
                "longitude": self.raw_data.get("lon"),
                "timezone": self.raw_data.get("timezone"),
                "timezone_offset": self.raw_data.get("timezone_offset"),
                "created_at": self.ingested_at,
            }
        ]

    def get_weather_types_data(self) -> List[Dict]:
        """Extracts unique weather information across all available blocks."""
        weather_types = []

        if self.is_historical:
            search_blocks = self.raw_data.get("data", [])
        else:
            # Check current, hourly, and daily
            search_blocks = []
            if "current" in self.raw_data:
                search_blocks.append(self.raw_data["current"])
            search_blocks.extend(self.raw_data.get("hourly", []))
            search_blocks.extend(self.raw_data.get("daily", []))

        for entry in search_blocks:
            for weather_info in entry.get("weather", []):
                weather_types.append(
                    {
                        "weather_type_id": weather_info.get("id"),
                        "main_category": weather_info.get("main"),
                        "description": weather_info.get("description"),
                        "icon_code": weather_info.get("icon"),
                    }
                )

        if not weather_types:
            return []

        return (
            pd.DataFrame(weather_types)
            .drop_duplicates("weather_type_id")
            .to_dict(orient="records")
        )

    def get_current_weather_data(self) -> List[Dict]:
        """Maps 'current' (OneCall) OR 'historical' (TimeMachine) to current_weather table."""
        if self.is_historical:
            data_list = self.raw_data.get("data", [])
            curr = data_list[0] if data_list else {}
        else:
            curr = self.raw_data.get("current", {})

        if not curr:
            return []

        return [
            {
                "location_id": self.location_id,
                "weather_type_id": curr.get("weather", [{}])[0].get("id"),
                "dt": self._to_dt(curr.get("dt")),
                "sunrise": self._to_dt(curr.get("sunrise")),
                "sunset": self._to_dt(curr.get("sunset")),
                "temp": curr.get("temp"),
                "feels_like": curr.get("feels_like"),
                "pressure": curr.get("pressure"),
                "humidity": curr.get("humidity"),
                "dew_point": curr.get("dew_point"),
                "uvi": curr.get("uvi"),
                "clouds": curr.get("clouds"),
                "visibility": curr.get("visibility"),
                "wind_speed": curr.get("wind_speed"),
                "wind_deg": curr.get("wind_deg"),
                "wind_gust": curr.get("wind_gust"),
                "rain_1h": (
                    curr.get("rain", {}).get("1h", None)
                    if isinstance(curr.get("rain"), dict)
                    else None
                ),
                "snow_1h": (
                    curr.get("snow", {}).get("1h", None)
                    if isinstance(curr.get("snow"), dict)
                    else None
                ),
                "ingested_at": self.ingested_at,
            }
        ]

    def get_minute_forecast_data(self) -> List[Dict]:
        if self.is_historical:
            return []

        minutes = self.raw_data.get("minutely", [])
        df = pd.DataFrame(minutes)
        if df.empty:
            return []

        df["location_id"] = self.location_id
        df["dt"] = self._to_dt(df["dt"])
        return df[["location_id", "dt", "precipitation"]].to_dict(orient="records")

    def get_hourly_forecast_data(self) -> List[Dict]:
        if self.is_historical:
            return []

        hourly = self.raw_data.get("hourly", [])
        if not hourly:
            return []

        df = pd.json_normalize(hourly)
        
        logger.info(f"Processing {len(df)} hourly records for location {self.location_id}")
        
        df["location_id"] = self.location_id
        df["dt"] = self._to_dt(df["dt"])
        df["weather_type_id"] = df["weather"].apply(lambda x: x[0]["id"] if x else None)
        df["ingested_at"] = self.ingested_at

        # Rain/Snow handling
        df["rain_1h"] = df["rain.1h"] if "rain.1h" in df.columns else None
        df["snow_1h"] = df["snow.1h"] if "snow.1h" in df.columns else None
        df["wind_gust"] = df["wind_gust"] if "wind_gust" in df.columns else None

        cols = [
            "location_id",
            "weather_type_id",
            "dt",
            "temp",
            "feels_like",
            "pressure",
            "humidity",
            "dew_point",
            "uvi",
            "clouds",
            "visibility",
            "wind_speed",
            "wind_deg",
            "wind_gust",
            "pop",
            "rain_1h",
            "snow_1h",
            "ingested_at",
        ]
        return df.reindex(columns=cols).replace(np.nan, None).to_dict(orient="records")

    def get_daily_forecast_data(self) -> List[Dict]:
        if self.is_historical:
            return []

        daily = self.raw_data.get("daily", [])
        if not daily:
            return []

        df = pd.json_normalize(daily, sep="_")
        logger.info(f"Processing {len(df)} daily records for location {self.location_id}")
        df["location_id"] = self.location_id
        df["dt"] = self._to_dt(df["dt"])
        df["weather_type_id"] = df["weather"].apply(lambda x: x[0]["id"] if x else None)
        df["ingested_at"] = self.ingested_at

        # Rain/Snow handling
        df["rain_mm"] = df["rain"] if "rain" in df.columns else None
        df["snow_mm"] = df["snow"] if "snow" in df.columns else None

        for ts_col in ["sunrise", "sunset", "moonrise", "moonset"]:
            if ts_col in df.columns:
                df[ts_col] = self._to_dt(df[ts_col])

        mapping = {
            "feels_like_morn": "feels_morn",
            "feels_like_day": "feels_day",
            "feels_like_eve": "feels_eve",
            "feels_like_night": "feels_night",
        }
        df = df.rename(columns=mapping)

        cols = [
            "location_id",
            "weather_type_id",
            "dt",
            "sunrise",
            "sunset",
            "moonrise",
            "moonset",
            "moon_phase",
            "summary",
            "temp_morn",
            "temp_day",
            "temp_eve",
            "temp_night",
            "temp_min",
            "temp_max",
            "feels_morn",
            "feels_day",
            "feels_eve",
            "feels_night",
            "pressure",
            "humidity",
            "dew_point",
            "wind_speed",
            "wind_deg",
            "wind_gust",
            "clouds",
            "pop",
            "uvi",
            "rain_mm",
            "snow_mm",
            "ingested_at",
        ]

        return df.reindex(columns=cols).replace(np.nan, None).to_dict(orient="records")

    def get_alerts_data(self) -> List[Dict]:
        if self.is_historical:
            return []

        alerts = self.raw_data.get("alerts", [])
        results = []
        for a in alerts:
            results.append(
                {
                    "location_id": self.location_id,
                    "sender_name": a.get("sender_name"),
                    "event": a.get("event"),
                    "start_dt": self._to_dt(a.get("start")),
                    "end_dt": self._to_dt(a.get("end")),
                    "description": a.get("description"),
                    "tags": a.get("tags", []),
                    "ingested_at": self.ingested_at,
                }
            )
        return results
