UPSERT_LOCATIONS = """
INSERT INTO weather.locations (location_id, latitude, longitude, timezone, timezone_offset, created_at)
VALUES (%(location_id)s, %(latitude)s, %(longitude)s, %(timezone)s, %(timezone_offset)s, %(created_at)s)
ON CONFLICT (location_id) DO UPDATE SET
    timezone = EXCLUDED.timezone,
    timezone_offset = EXCLUDED.timezone_offset;
"""

UPSERT_WEATHER_TYPES = """
INSERT INTO weather.weather_types (weather_type_id, main_category, description, icon_code)
VALUES (%(weather_type_id)s, %(main_category)s, %(description)s, %(icon_code)s)
ON CONFLICT (weather_type_id) DO UPDATE SET
    main_category = EXCLUDED.main_category,
    description = EXCLUDED.description,
    icon_code = EXCLUDED.icon_code;
"""

UPSERT_CURRENT = """
INSERT INTO weather.current_weather (
    location_id, weather_type_id, dt, sunrise, sunset, temp, feels_like, 
    pressure, humidity, dew_point, uvi, clouds, visibility, wind_speed, 
    wind_deg, wind_gust, rain_1h, snow_1h, ingested_at, updated_at
) VALUES (
    %(location_id)s, %(weather_type_id)s, %(dt)s, %(sunrise)s, %(sunset)s, %(temp)s, %(feels_like)s, 
    %(pressure)s, %(humidity)s, %(dew_point)s, %(uvi)s, %(clouds)s, %(visibility)s, %(wind_speed)s, 
    %(wind_deg)s, %(wind_gust)s, %(rain_1h)s, %(snow_1h)s, %(ingested_at)s, %(ingested_at)s
)
ON CONFLICT (location_id, dt) DO UPDATE SET
    weather_type_id = EXCLUDED.weather_type_id,
    sunrise = EXCLUDED.sunrise,
    sunset = EXCLUDED.sunset,
    temp = EXCLUDED.temp,
    feels_like = EXCLUDED.feels_like,
    pressure = EXCLUDED.pressure,
    humidity = EXCLUDED.humidity,
    dew_point = EXCLUDED.dew_point,
    uvi = EXCLUDED.uvi,
    clouds = EXCLUDED.clouds,
    visibility = EXCLUDED.visibility,
    wind_speed = EXCLUDED.wind_speed,
    wind_deg = EXCLUDED.wind_deg,
    wind_gust = EXCLUDED.wind_gust,
    rain_1h = EXCLUDED.rain_1h,
    snow_1h = EXCLUDED.snow_1h,
    updated_at = EXCLUDED.ingested_at;
"""

UPSERT_MINUTE = """
INSERT INTO weather.minute_forecast (location_id, dt, precipitation)
VALUES (%(location_id)s, %(dt)s, %(precipitation)s)
ON CONFLICT (location_id, dt) DO UPDATE SET
    precipitation = EXCLUDED.precipitation;
"""

UPSERT_HOURLY = """
INSERT INTO weather.hourly_forecast (
    location_id, weather_type_id, dt, temp, feels_like, pressure, 
    humidity, dew_point, uvi, clouds, visibility, wind_speed, 
    wind_deg, wind_gust, pop, rain_1h, snow_1h, ingested_at, updated_at
) VALUES (
    %(location_id)s, %(weather_type_id)s, %(dt)s, %(temp)s, %(feels_like)s, %(pressure)s, 
    %(humidity)s, %(dew_point)s, %(uvi)s, %(clouds)s, %(visibility)s, %(wind_speed)s, 
    %(wind_deg)s, %(wind_gust)s, %(pop)s, %(rain_1h)s, %(snow_1h)s, %(ingested_at)s, %(ingested_at)s
)
ON CONFLICT (location_id, dt) DO UPDATE SET
    weather_type_id = EXCLUDED.weather_type_id,
    temp = EXCLUDED.temp,
    feels_like = EXCLUDED.feels_like,
    pressure = EXCLUDED.pressure,
    humidity = EXCLUDED.humidity,
    dew_point = EXCLUDED.dew_point,
    uvi = EXCLUDED.uvi,
    clouds = EXCLUDED.clouds,
    visibility = EXCLUDED.visibility,
    wind_speed = EXCLUDED.wind_speed,
    wind_deg = EXCLUDED.wind_deg,
    wind_gust = EXCLUDED.wind_gust,
    pop = EXCLUDED.pop,
    rain_1h = EXCLUDED.rain_1h,
    snow_1h = EXCLUDED.snow_1h,
    updated_at = EXCLUDED.ingested_at;
"""


UPSERT_DAILY = """
INSERT INTO weather.daily_forecast (
    location_id, weather_type_id, dt, sunrise, sunset, moonrise, moonset, 
    moon_phase, summary, temp_morn, temp_day, temp_eve, temp_night, 
    temp_min, temp_max, feels_morn, feels_day, feels_eve, feels_night, 
    pressure, humidity, dew_point, wind_speed, wind_deg, wind_gust, 
    clouds, pop, uvi, rain_mm, snow_mm, ingested_at, updated_at
) VALUES (
    %(location_id)s, %(weather_type_id)s, %(dt)s, %(sunrise)s, %(sunset)s, %(moonrise)s, %(moonset)s, 
    %(moon_phase)s, %(summary)s, %(temp_morn)s, %(temp_day)s, %(temp_eve)s, %(temp_night)s, 
    %(temp_min)s, %(temp_max)s, %(feels_morn)s, %(feels_day)s, %(feels_eve)s, %(feels_night)s, 
    %(pressure)s, %(humidity)s, %(dew_point)s, %(wind_speed)s, %(wind_deg)s, %(wind_gust)s, 
    %(clouds)s, %(pop)s, %(uvi)s, %(rain_mm)s, %(snow_mm)s, %(ingested_at)s, %(ingested_at)s
)
ON CONFLICT (location_id, dt) DO UPDATE SET
    weather_type_id = EXCLUDED.weather_type_id,
    sunrise = EXCLUDED.sunrise,
    sunset = EXCLUDED.sunset,
    moonrise = EXCLUDED.moonrise,
    moonset = EXCLUDED.moonset,
    moon_phase = EXCLUDED.moon_phase,
    summary = EXCLUDED.summary,
    temp_morn = EXCLUDED.temp_morn,
    temp_day = EXCLUDED.temp_day,
    temp_eve = EXCLUDED.temp_eve,
    temp_night = EXCLUDED.temp_night,
    temp_min = EXCLUDED.temp_min,
    temp_max = EXCLUDED.temp_max,
    feels_morn = EXCLUDED.feels_morn,
    feels_day = EXCLUDED.feels_day,
    feels_eve = EXCLUDED.feels_eve,
    feels_night = EXCLUDED.feels_night,
    pressure = EXCLUDED.pressure,
    humidity = EXCLUDED.humidity,
    dew_point = EXCLUDED.dew_point,
    wind_speed = EXCLUDED.wind_speed,
    wind_deg = EXCLUDED.wind_deg,
    wind_gust = EXCLUDED.wind_gust,
    clouds = EXCLUDED.clouds,
    pop = EXCLUDED.pop,
    uvi = EXCLUDED.uvi,
    rain_mm = EXCLUDED.rain_mm,
    snow_mm = EXCLUDED.snow_mm,
    updated_at = EXCLUDED.ingested_at;
"""

UPSERT_ALERTS = """
INSERT INTO weather.alerts (
    location_id, sender_name, event, start_dt, end_dt, description, tags, ingested_at, updated_at
) VALUES (
    %(location_id)s, %(sender_name)s, %(event)s, %(start_dt)s, %(end_dt)s, 
    %(description)s, %(tags)s, %(ingested_at)s, %(ingested_at)s
)
ON CONFLICT (location_id, event, start_dt) DO UPDATE SET
    sender_name = EXCLUDED.sender_name,
    end_dt = EXCLUDED.end_dt,
    description = EXCLUDED.description,
    tags = EXCLUDED.tags,
    updated_at = EXCLUDED.ingested_at;
"""
