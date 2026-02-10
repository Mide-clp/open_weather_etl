# 🌦️ Weather ETL Pipeline

A resilient, 3rd Normal Form (3NF) data pipeline designed to ingest, transform, and store high-resolution weather data using **Astro (Airflow)** and **PostgreSQL**.

## 🚀 Key Features

* **API Routing**: Automatically toggles between `One Call` and `Time Machine` endpoints based on execution date.
* **Transactional Integrity(ATOMIC)**: Implements "All-or-Nothing" loading logic. If one table fails, the entire transaction rolls back.
* **3NF Normalized Schema**: Optimized for data integrity with composite natural keys.
* **Idempotent Backfills**: Designed to handle re-runs and historical loads without duplicating data using `ON CONFLICT` logic.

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
│   └── database/
│       ├── load.py             # Loader: Manages Atomic Transactions and execute_batch
│       └── queries.py          # SQL Manifest: (Upsert) queries
├── sql/
│   └── schema.sql              # DDL: Full 3NF schema with Composite Primary Keys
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

## 🛠️ Setup & Installation

1. **Clone the Repository**:
```bash
git clone 
astro dev start
```

2. **Configure Connections**:
   * Go to the Airflow UI (localhost:8080).
   * Add a `Variable`: `OPENWEATHER_API_KEY`.
   * Add a `Connection`: `postgres_default` pointing to your DB.

3. **Initialize Schema**:
   * Run the provided `schema.sql` (found in docs) to create the `weather` schema and tables.

## 📊 Data Design Logic
* **Deduplication**: We use a composite primary key `(location_id, dt)` across measurement tables.
* **Auditability**: Every row tracks `ingested_at` (lineage) and `updated_at` (most recent forecast refresh).


