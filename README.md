# UK Grid Carbon Intensity Pipeline

An automated data pipeline that collects half-hourly UK electricity carbon
intensity and generation-mix data together with regional weather, and models
it into bronze / silver / gold layers to answer questions such as:

- How much cleaner is the grid on windy days?
- Which regions have the lowest carbon intensity, and when?
- How has the generation mix changed over time?

> 🚧 Work in progress - built incrementally. See the progress checklist below.

## Architecture

```mermaid
flowchart LR
    A[Carbon Intensity API] --> C[Python ingestion]
    B[Open-Meteo API] --> C
    C --> D[(Bronze<br/>raw JSON)]
    D --> E[(Silver<br/>cleaned, typed, deduplicated)]
    E --> F[(Gold<br/>aggregates & views)]
    F --> G[Streamlit dashboard]
```

## Progress

- [x] Week 1 - Ingestion to bronze (raw JSON with metadata, retries, tests)
- [ ] Week 2 - Cloud database + dbt silver/gold models + data tests
- [ ] Week 3 - Scheduling with GitHub Actions, incremental loads, dashboard
- [ ] Documentation and demo

## Project structure

```
ingestion/          bronze-layer ingestion package
  config.py         URLs, datasets, regions
  client.py         HTTP session with retries/backoff
  bronze.py         writes raw responses + metadata, date-partitioned
  sources.py        Carbon Intensity + Open-Meteo ingestion logic
run_ingest.py       command-line entry point
explore/            API exploration script
tests/              unit tests (no network needed)
```

## Run it locally

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest                              # run tests
python run_ingest.py                # ingest the last 24 hours
python run_ingest.py --days 7       # backfill a week
```

## Design decisions

- **Raw data is stored untouched in bronze** with an `_meta` envelope
  (ingestion time, request URL, run ID) for lineage and reprocessing.
- **Date-partitioned folders** (`ingest_date=YYYY-MM-DD`) so downstream tools
  can read only the partitions they need.
- **Retries with exponential backoff** so temporary API errors don't break a
  scheduled run; one failed request is logged without stopping the others.
- **Atomic file writes** so a crash never leaves a half-written file.

## Data sources

- Carbon intensity: [Carbon Intensity API](https://carbonintensity.org.uk/) - NESO (formerly National Grid ESO)
- Weather: [Weather data by Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0)
