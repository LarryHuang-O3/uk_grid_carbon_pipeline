# API Exploration Notes

Findings from profiling the Carbon Intensity API and the Open-Meteo API
before designing the pipeline.

## Data sources at a glance

| | Carbon Intensity API | Open-Meteo API |
|---|---|---|
| Granularity | 30 minutes | 1 hour |
| Timezone | UTC | UTC (requested explicitly) |
| Shape | Nested JSON (lists inside dicts) | Dict of equal-length lists |
| Values | Forecast and actual (national), forecast only (regional) | Past measurements plus future forecasts |

## 1. How can half-hourly carbon data be joined with hourly weather data?

There are two options:

- **Aggregate carbon to hourly:** average the two half-hours in each hour,
  then join on the hour. This is simple, but loses detail.
- **Keep carbon half-hourly:** assign each half-hour the weather of the hour
  it falls in (e.g. 10:00 and 10:30 both use the 10:00 weather). This keeps
  the full carbon detail.

The choice depends on the question each gold table answers.

## 2. Does regional data have actual values, or only forecasts?

Regional data contains **forecast values only**. National data contains both
forecast and actual.

This means the dashboard must label regional figures as *forecast* carbon
intensity. It cannot claim that a region actually emitted a given amount.
Presenting predictions as measured facts would be misleading.

Because national data has both values, it can be used to measure **forecast
accuracy** (forecast minus actual), which is a possible extra dashboard feature.

## 3. Are the timestamps in UTC, and why does it matter?

Yes, all timestamps are in UTC. This matters because UK local time changes
twice a year:

- In **October**, the clocks go back, so 01:00–02:00 local time occurs twice,
  which would create rows that look like duplicates.
- In **March**, the clocks go forward, so one hour is skipped.

In UTC, every timestamp is unique and every day has exactly 48 half-hours.
**Rule:** store all data in UTC and convert to UK time only in the dashboard.

## 4. Where should duplicates be removed?

If the pipeline runs every hour and fetches the last 24 hours, the same
half-hour is fetched many times.

- **Bronze:** keep every copy unchanged, so all data can be traced back to
  its original source.
- **Silver:** remove duplicates as part of data cleaning. When duplicates
  exist, keep the **most recently fetched** record, because forecasts are
  updated over time. This requires storing the ingestion time with each record.
- **Gold:** contains only clean, final tables and views for analysis.

## 5. Regions

| regionid | shortname |
|---|---|
| 1 | North Scotland |
| 2 | South Scotland |
| 3 | North West England |
| 4 | North East England |
| 5 | Yorkshire |
| 6 | North Wales & Merseyside |
| 7 | South Wales |
| 8 | West Midlands |
| 9 | East Midlands |
| 10 | East England |
| 11 | South West England |
| 12 | South England |
| 13 | London |
| 14 | South East England |

**Important:** IDs 15 and above (e.g. 15 = England) are **aggregates** of
several regions, not regions themselves. They must be excluded from
region-level analysis, otherwise the same areas would be counted twice.

Example snapshot (28 Nov 2026, ~10:00 UTC): North Scotland had a forecast
intensity of 0 gCO2/kWh, while South West England had 371.

## Other findings

- **Weather units:** the API reports units separately in `hourly_units`.
  Wind speed defaults to km/h, so the pipeline should request units
  explicitly (m/s) to avoid ambiguity.
- **Weather forecasts:** Open-Meteo returns recent measurements *plus* future
  forecast values. Forecast values change between fetches, so the silver
  layer should keep the most recently fetched value for each hour.
- **Defensive parsing:** some Carbon Intensity endpoints return `data` as a
  list and others as a dict (e.g. `/generation` returns a dict), so the code
  must check the type before reading it.
- **One-day window:** requesting one day returned [X] rows instead of 48.
  [Explain why after checking the first and last timestamps.]