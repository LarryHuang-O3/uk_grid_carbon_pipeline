# API Exploration Notes

Before writing the pipeline, I explored both APIs to understand what the
raw data looks like. These are my findings.

## Quick comparison

| | Carbon Intensity API | Open-Meteo (weather) |
|---|---|---|
| How often | Every 30 minutes | Every hour |
| Timezone | UTC | UTC (I set this myself) |
| JSON shape | Nested (lists inside dicts) | Simple (dict of lists) |
| Values | National: forecast + actual. Regional: forecast only | Past data + future forecast |

## 1. How do I join half-hourly and hourly data?

I can either:
- average the two half-hours in each hour so both datasets are hourly, or
- keep the carbon data half-hourly and give both half-hours the same weather
  (10:00 and 10:30 both use the 10:00 weather).

The first is simpler, but the second keeps more detail. I'll decide when I
build the gold layer, depending on what each table needs to answer.

## 2. Does regional data have actual values?

No, regional data only has forecasts. National data has both.

This means my dashboard has to say "forecast" for regional numbers. I can't
say a region *actually* produced a certain amount, because the API only
gives predictions.

Idea for later: national data has both values, so I could show how accurate
the forecasts are (forecast minus actual).

## 3. Why use UTC?

The UK changes its clocks twice a year. In October, 01:00-02:00 happens
twice, which would look like duplicate rows. In March, one hour is skipped.
UTC never changes, so every timestamp is unique. I'll store everything in
UTC and only convert to UK time in the dashboard.

## 4. Where should I remove duplicates?

My pipeline will fetch the same half-hours more than once, so there will be
duplicates.

- Bronze: keep everything as it is, so I can always trace data back to the source.
- Silver: remove the duplicates here. I'll keep the most recently fetched
  copy, because forecasts get updated. To do this, I need to save the time
  each record was fetched.
- Gold: only clean, final tables for analysis.

## 5. Regions

| ID | Region |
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

IDs 15-18 (England, Scotland, Wales, GB) are totals of other regions, not
real regions. I need to keep them separate in my analysis, otherwise I'd
count the same areas twice.

Interesting: on 28 Nov at around 10:00, North Scotland was at 0 gCO2/kWh
while South West England was at 371.

## Other things I noticed

- Wind speed is in km/h by default. I'll ask for m/s in the pipeline so
  the units are always clear.
- The weather API also gives future forecasts, and these change every time
  I fetch them. In silver I'll keep the latest value for each hour.
- Some Carbon Intensity endpoints return `data` as a list and others as a
  dict (e.g. `/generation`), so my code needs to check which one it is.
- When I tested an invalid URL, the API didn't return an error status.
  Instead it returned a normal response with an error message inside:
  `{"error": {"code": "400 Bad Request", ...}}`. So I can't just trust
  the status code. My pipeline needs to check that the response actually
  contains data.
- When I asked for one day of data, I got [X] rows instead of 48.
  [Add the reason after checking the first and last timestamps.]