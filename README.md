# 🌦️ Weather ETL Pipeline

A resilient, 3rd Normal Form (3NF) data pipeline designed to ingest, transform, and store high-resolution weather data using **Astro (Airflow)** and **PostgreSQL**.

## 🚀 Key Features

* **API Routing**: Automatically toggles between `One Call` and `Time Machine` endpoints based on execution date.
* **Transactional Integrity(ATOMIC)**: Implements "All-or-Nothing" loading logic. If one table fails, the entire transaction rolls back.
* **3NF Normalized Schema**: Optimized for data integrity with composite natural keys.
* **Idempotent Backfills**: Designed to handle re-runs and historical loads without duplicating data

## 🏗️ Technical Stack

* **Orchestrator**: [Astro CLI](https://www.astronomer.io/software/) (Airflow)
* **Language**: Python 3.12 (Pandas for transformation)
* **Database**: PostgreSQL
* **API**: OpenWeatherMap One Call 3.0

## 📂 Project Structure
```
.
├── dags/
│   └── weather_etl.py          # DAG: Orchestrates Extract, Transform, and Load tasks
├── include/
│   ├── api/
│   │   └── openweather.py      # API Client: Handles Routing (Historical vs. Forecast) API request
│   ├── processing/
│   │   └── transformer.py      # Logic: Sanitizes NaN, formats ISO strings, and flattens JSON
│   ├──helpers/
│   │   ├── utils.py            # helper function used in code logic and dags
│   │   └── slack.py            # module handling notification during failure
│   ├── database/
│   │    ├── load.py             # Loader: Manages Atomic Transactions and execute_batch
│   │    └── queries.py          # SQL Manifest: (Upsert) queries
│   └── sql/
│        └── schema.sql          # DDL: Full 3NF schema with Composite Primary Keys
├── tests/
│   ├── api/
│   │   └── test_openweather.py # Unit Tests: Verifies API routing and error handling
│   └── processing/
│       └── test_transformer.py # Unit Tests: Verifies NaN cleaning and 3NF mapping
├── .astro/                     # Astro: Configuration files for the local environment
├── Dockerfile                  # Container: Custom image definition for Airflow workers
├── packages.txt                # OS-level dependencies (e.g., libpq-dev for Postgres)
├── requirements.txt            # Python dependencies (pandas, requests, psycopg2-binary)
└── README.md                   # Documentation: Architecture, setup, and design logic
```

## 🏛️ Architecture Design
```mermaid
graph TD
    subgraph External_API
        OWM[OpenWeather One Call 3.0]
    end

    subgraph Airflow_Orchestration
        E[Extract: Onecall Or Timemachine]
        T[Transform: Pandas Sanitizer]
        L[Load: Transactional Batch Loader]
    end

    subgraph Postgres_3NF
        direction TB
        LOC[weather.locations]
        WTYPE[weather.weather_types]
        
        FACT_CUR[weather.current_weather]
        FACT_MIN[weather.minute_forecast]
        FACT_HOUR[weather.hourly_forecast]
        FACT_DAY[weather.daily_forecast]
        FACT_ALRT[weather.alerts]
    end

    OWM -->|JSON| E
    E -->|Route logic| T
    T -->|ISO Strings & NaN Cleaned| L
    
    %% Transactional Order
    L -->|1| LOC
    L -->|2| WTYPE
    L -->|3| FACT_CUR
    L -->|4| FACT_MIN
    L -->|5| FACT_HOUR
    L -->|6| FACT_DAY
    L -->|7| FACT_ALRT

    %% Relationships
    LOC --> FACT_CUR & FACT_MIN & FACT_HOUR & FACT_DAY & FACT_ALRT
    WTYPE --> FACT_CUR & FACT_HOUR & FACT_DAY
```

### 🖼️ Airflow DAG Graph
![Airflow DAG](./asset/airflow_dag.png)

## 🛠️ Setup & Installation

1. **Clone the Repository**:
```bash
git clone https://github.com/Mide-clp/open_weather_etl.git
astro dev start
```

2. **Configure Connections**:
   * Go to the Airflow UI (localhost:8080).
   * Add a `Variable`: `OPENWEATHER_API_KEY`.
   * Add a `Connection`: `postgres_default` pointing to your DB.

3. **Initialize Schema**:
   * Run the provided `schema.sql` (found in docs) to create the `weather` schema and tables.

4. **Configure Notifications (Optional)**:
   * Add a `Variable` (or Environment Variable) named `SLACK_WEBHOOK` containing your Slack incoming webhook URL.
   * This enables automatic Slack alerts on DAG failures.
   
   ![Slack Notification](./asset/slack_notification.png)

## 📊 Data Design Logic
* **Deduplication**: We use a composite primary key `(location_id, dt)` across measurement tables.
* **Auditability**: Every row tracks `ingested_at` (lineage) and `updated_at` (most recent forecast refresh).


## 🗄️ Database Schema
```mermaid
erDiagram
    locations ||--o{ current_weather : "one-to-many"
    locations ||--o{ hourly_forecast : "one-to-many"
    locations ||--o{ daily_forecast : "one-to-many"
    locations ||--o{ minute_forecast : "one-to-many"
    locations ||--o{ alerts : "one-to-many"
    weather_types ||--o{ current_weather : "one-to-many"
    weather_types ||--o{ hourly_forecast : "one-to-many"
    weather_types ||--o{ daily_forecast : "one-to-many"

    locations {
        varchar location_id "🔑"
        decimal latitude
        decimal longitude
        varchar timezone
        integer timezone_offset
        timestamptz created_at
    }

    weather_types {
        integer weather_type_id "🔑"
        varchar main_category
        varchar description
        varchar icon_code
    }

    current_weather {
        varchar location_id "🔑🔗"
        timestamptz dt "🔑"
        integer weather_type_id "🔗"
        timestamptz sunrise
        timestamptz sunset
        numeric temp
        numeric feels_like
        integer pressure
        integer humidity
        numeric dew_point
        numeric uvi
        integer clouds
        integer visibility
        numeric wind_speed
        integer wind_deg
        numeric wind_gust
        numeric rain_1h
        numeric snow_1h
        timestamptz ingested_at
        timestamptz updated_at
    }

    hourly_forecast {
        varchar location_id "🔑🔗"
        timestamptz dt "🔑"
        integer weather_type_id "🔗"
        numeric temp
        numeric feels_like
        integer pressure
        integer humidity
        numeric dew_point
        numeric uvi
        integer clouds
        integer visibility
        numeric wind_speed
        integer wind_deg
        numeric wind_gust
        numeric pop
        numeric rain_1h
        numeric snow_1h
        timestamptz ingested_at
        timestamptz updated_at
    }

    daily_forecast {
        varchar location_id "🔑🔗"
        timestamptz dt "🔑"
        integer weather_type_id "🔗"
        timestamptz sunrise
        timestamptz sunset
        timestamptz moonrise
        timestamptz moonset
        numeric moon_phase
        text summary
        numeric temp_morn
        numeric temp_day
        numeric temp_eve
        numeric temp_night
        numeric temp_min
        numeric temp_max
        numeric feels_morn
        numeric feels_day
        numeric feels_eve
        numeric feels_night
        integer pressure
        integer humidity
        numeric dew_point
        numeric wind_speed
        integer wind_deg
        numeric wind_gust
        integer clouds
        numeric pop
        numeric uvi
        numeric rain_mm
        numeric snow_mm
        timestamptz ingested_at
        timestamptz updated_at
    }

    minute_forecast {
        varchar location_id "🔑🔗"
        timestamptz dt "🔑"
        numeric precipitation
    }

    alerts {
        varchar location_id "🔑🔗"
        text event "🔑"
        timestamptz start_dt "🔑"
        text sender_name
        timestamptz end_dt
        text description
        text[] tags
        timestamptz ingested_at
        timestamptz updated_at
    }
```

**Legend:**
- 🔑 = Primary Key
- 🔗 = Foreign Key
- 🔑🔗 = Both (part of composite primary key AND foreign key reference)