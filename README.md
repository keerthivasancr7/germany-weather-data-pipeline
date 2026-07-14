# Germany Weather Data Pipeline

A data engineering portfolio project that builds a small analytics warehouse from Open-Meteo weather data for major German cities.

## Why this project matters

This project demonstrates practical junior data engineering skills:

- API data extraction from a public source
- Batch ETL pipeline design
- Python-based ingestion and transformation
- SQLite analytics warehouse for local reproducibility
- SQL data marts for reporting
- Data quality checks and duplicate protection
- Recruiter-friendly documentation and reproducible setup

## Architecture

```text
Open-Meteo Archive API
        ↓
Python Extractor
        ↓
Raw JSON files: data/raw/
        ↓
Python Loader
        ↓
SQLite warehouse: data/processed/weather_warehouse.db
        ↓
SQL analytics views
        ↓
Dashboard-ready marts
```

## Dataset

Source: [Open-Meteo Archive API](https://open-meteo.com/)

Cities included:

- Berlin
- Hamburg
- Munich
- Cologne
- Frankfurt

Daily metrics:

- Maximum temperature
- Minimum temperature
- Mean temperature
- Precipitation
- Rain
- Maximum wind speed

## How to run

```bash
python3 -m src.run_pipeline --days-back 14
```

Or run for a specific historical date range:

```bash
python3 -m src.run_pipeline --start-date 2026-07-01 --end-date 2026-07-14
```

## Example output

```text
Extracted files: 5
Loaded/updated rows: 70
Cities: 5
Daily weather rows: 70
Summary:
- Berlin: 14 days, avg temp 22.1°C, precipitation 12.3 mm
```

## Analytics marts

### `mart_city_weather_daily`

Daily city-level weather table with temperature range and precipitation category.

### `mart_city_weather_summary`

City-level aggregate table with observed days, average temperature, total precipitation, and wind speed metrics.

## Data quality

The pipeline includes:

- Primary key on `(city_id, weather_date)` to prevent duplicate daily rows
- City dimension table with stable city IDs
- Foreign key from facts to city dimension
- Repeatable upsert loading
- Tests for duplicates and analytics output

Run tests after the pipeline:

```bash
python3 -m unittest discover -s tests
```

## Skills demonstrated

Python, SQL, ETL, batch processing, API ingestion, data warehousing, data modeling, data quality, SQLite, analytics engineering, reproducible pipelines.

## Next improvements

- Add PostgreSQL + Docker Compose version
- Add dbt models
- Add Streamlit dashboard
- Add Airflow DAG orchestration
- Add CI checks with GitHub Actions
