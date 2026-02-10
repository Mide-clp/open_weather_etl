import logging
from pendulum import datetime
from airflow.decorators import dag, task
from airflow.models import Variable
from airflow.operators.empty import EmptyOperator
from include.api.openweather import OpenWeatherAPI
from include.processing.transformer import WeatherTransformer
from include.helpers.slack import send_notification

from include.database.load import WeatherDatabaseLoader
from include.database import queries
from pendulum import duration

logger = logging.getLogger("airflow.task")

# Configuration for multiple locations
LOCATIONS = [
    {"name": "Lagos", "lat": 6.5244, "lon": 3.3792},
    {"name": "New York", "lat": 40.7128, "lon": -74.0060},
    {"name": "Syracuse, New York", "lat": 43.047939, "lon": -76.147453},
]

default_args = {
    "owner": "mide", 
    "retries": 2, 
    "retry_delay": duration(minutes=1),
    "on_failure_callback": send_notification,
}
@dag(
    dag_id="weather_data_pipeline",
    schedule_interval="@hourly",
    start_date=datetime(2026, 2, 10),
    catchup=True,  # This triggers our Time Machine historical logic
    max_active_runs=3,
    tags=["weather"],
    default_args=default_args,
)
def weather_pipeline():

    start = EmptyOperator(task_id="start_task")
    end = EmptyOperator(task_id="end_task", trigger_rule="none_failed")

    @task(retries=3)
    def extract(location: dict, **context):
        api_key = Variable.get("OPENWEATHER_API_KEY")
        logical_date = context["logical_date"]
        logger.info(f"Extracting weather data for {location['name']} ({location['lat']}, {location['lon']}) at {logical_date}")

        client = OpenWeatherAPI(api_key=api_key)
        return client.fetch_weather_data(location["lat"], location["lon"], logical_date)

    @task(trigger_rule="none_failed")
    def transform(raw_json: dict, **context):
        ingested_at = context["logical_date"].strftime("%Y-%m-%dT%H:%M:%SZ")
        logger.info(f"Transforming data ingested at {ingested_at}")
        transformer = WeatherTransformer(raw_json, ingested_at=ingested_at)

        return {
            "locations": transformer.get_locations_data(),
            "weather_types": transformer.get_weather_types_data(),
            "current": transformer.get_current_weather_data(),
            "hourly": transformer.get_hourly_forecast_data(),
            "daily": transformer.get_daily_forecast_data(),
            "minutes": transformer.get_minute_forecast_data(),
            "alerts": transformer.get_alerts_data(),
        }

    @task(trigger_rule="none_failed")
    def load(data: dict):
        logger.info("Starting database load...")
        loader = WeatherDatabaseLoader()

        # Upsert in order of dependency
        manifest = [
            (queries.UPSERT_LOCATIONS, data['locations']),
            (queries.UPSERT_WEATHER_TYPES, data['weather_types']),
            (queries.UPSERT_CURRENT, data['current']),
            (queries.UPSERT_HOURLY, data['hourly']),
            (queries.UPSERT_DAILY, data['daily']),
            (queries.UPSERT_MINUTE, data['minutes']),
            (queries.UPSERT_ALERTS, data['alerts'])
        ]
        loader.execute_transactional_load(manifest)

    # Orchestrate for each location
    for loc in LOCATIONS:
        raw = extract(loc)
        clean = transform(raw)
        upsert = load(clean)

        start >> raw >> clean >> upsert >> end


weather_pipeline()
