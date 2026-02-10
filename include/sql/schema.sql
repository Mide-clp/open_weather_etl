CREATE SCHEMA IF NOT EXISTS weather;

DROP TABLE IF EXISTS weather.current_weather;
DROP TABLE IF EXISTS weather.hourly_forecast;
DROP TABLE IF EXISTS weather.daily_forecast;
DROP TABLE IF EXISTS weather.minute_forecast;
DROP TABLE IF EXISTS weather.alerts;
DROP TABLE IF EXISTS weather.locations;
DROP TABLE IF EXISTS weather.weather_types;

-- Locations Table
CREATE TABLE weather.locations (
    location_id VARCHAR(64) PRIMARY KEY,
    latitude DECIMAL(9,6) NOT NULL,
    longitude DECIMAL(9,6) NOT NULL,
    timezone VARCHAR(100),
    timezone_offset INTEGER,
    created_at TIMESTAMPTZ,
    UNIQUE(latitude, longitude)
);

-- Weather types
CREATE TABLE weather.weather_types (
    weather_type_id INTEGER PRIMARY KEY, 
    main_category VARCHAR(50),           
    description VARCHAR(255),            
    icon_code VARCHAR(10)                
);

-- Current Weather
CREATE TABLE weather.current_weather (
    location_id VARCHAR(64) REFERENCES weather.locations(location_id),
    weather_type_id INTEGER REFERENCES weather.weather_types(weather_type_id),
    dt TIMESTAMPTZ NOT NULL,
    sunrise TIMESTAMPTZ,
    sunset TIMESTAMPTZ,
    temp NUMERIC(5,2),
    feels_like NUMERIC(5,2),
    pressure INTEGER,
    humidity INTEGER,
    dew_point NUMERIC(5,2),
    uvi NUMERIC(4,2),
    clouds INTEGER,
    visibility INTEGER,
    wind_speed NUMERIC(5,2),
    wind_deg INTEGER,
    wind_gust NUMERIC(5,2),
    rain_1h NUMERIC(5,2), 
    snow_1h NUMERIC(5,2), 
    ingested_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    PRIMARY KEY (location_id, dt)
);


-- Minute Forecast
CREATE TABLE weather.minute_forecast (
    location_id VARCHAR(64) REFERENCES weather.locations(location_id),
    dt TIMESTAMPTZ NOT NULL,
    precipitation NUMERIC(5,2),
    PRIMARY KEY (location_id, dt)
);

-- Hourly Forecast
CREATE TABLE weather.hourly_forecast (
    location_id VARCHAR(64) REFERENCES weather.locations(location_id),
    weather_type_id INTEGER REFERENCES weather.weather_types(weather_type_id),
    dt TIMESTAMPTZ NOT NULL,
    temp NUMERIC(5,2),
    feels_like NUMERIC(5,2),
    pressure INTEGER,
    humidity INTEGER,
    dew_point NUMERIC(5,2),
    uvi NUMERIC(4,2),
    clouds INTEGER,
    visibility INTEGER,
    wind_speed NUMERIC(5,2),
    wind_deg INTEGER,
    wind_gust NUMERIC(5,2),
    pop NUMERIC(3,2),     
    rain_1h NUMERIC(5,2),
    snow_1h NUMERIC(5,2),
    ingested_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    PRIMARY KEY (location_id, dt)
);

-- Daily Forecast 
CREATE TABLE weather.daily_forecast (
    location_id VARCHAR(64) REFERENCES weather.locations(location_id),
    weather_type_id INTEGER REFERENCES weather.weather_types(weather_type_id),
    dt TIMESTAMPTZ NOT NULL,
    sunrise TIMESTAMPTZ,
    sunset TIMESTAMPTZ,
    moonrise TIMESTAMPTZ,
    moonset TIMESTAMPTZ,
    moon_phase NUMERIC(3,2),
    summary TEXT,
    -- Temperature 
    temp_morn NUMERIC(5,2),
    temp_day NUMERIC(5,2),
    temp_eve NUMERIC(5,2),
    temp_night NUMERIC(5,2),
    temp_min NUMERIC(5,2),
    temp_max NUMERIC(5,2),
    -- Feels
    feels_morn NUMERIC(5,2),
    feels_day NUMERIC(5,2),
    feels_eve NUMERIC(5,2),
    feels_night NUMERIC(5,2),
    pressure INTEGER,
    humidity INTEGER,
    dew_point NUMERIC(5,2),
    wind_speed NUMERIC(5,2),
    wind_deg INTEGER,
    wind_gust NUMERIC(5,2),
    clouds INTEGER,
    pop NUMERIC(3,2),
    uvi NUMERIC(4,2),
    rain_mm NUMERIC(5,2),
    snow_mm NUMERIC(5,2),
    ingested_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,
    PRIMARY KEY (location_id, dt)
);

-- Weather Alerts
CREATE TABLE weather.alerts (
    location_id VARCHAR(64) REFERENCES weather.locations(location_id),
    event TEXT NOT NULL,
    start_dt TIMESTAMPTZ NOT NULL,
    sender_name TEXT,
    end_dt TIMESTAMPTZ,
    description TEXT,
    tags TEXT[], 
    ingested_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ,

    PRIMARY KEY (location_id, event, start_dt)
);


-- Index for lookup table
CREATE INDEX idx_locations_coords ON weather.locations (latitude, longitude);

-- Indexes for time-series analysis and trends

-- Composite indexes for location search
CREATE INDEX idx_current_loc_dt ON weather.current_weather (location_id, dt DESC);
CREATE INDEX idx_hourly_loc_dt ON weather.hourly_forecast (location_id, dt DESC);
CREATE INDEX idx_daily_loc_dt ON weather.daily_forecast (location_id, dt DESC);

