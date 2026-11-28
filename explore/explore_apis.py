# %%
import json
import pandas as pd
import requests

CARBON = "https://api.carbonintensity.org.uk"
WEATHER = "https://api.open-meteo.com/v1/forecast"

def get(url, params=None):
    response = requests.get(
        url,
        params = params,
        headers = {"Accept" : "application/json"},
        timeout = 30 
    )
    response.raise_for_status()
    return response.json()

def peek(obj):
    print(json.dumps(obj, indent=2)[:1500])


# %%
# Cell 2: current national carbon intensity
national_now = get(f"{CARBON}/intensity")
peek(national_now)

# %%
# Cell 3: current generation mix
generation_now = get(f"{CARBON}/generation")
peek(generation_now)

data = generation_now["data"]
if isinstance(data, list):
    data = data[0]

mix_df = pd.DataFrame(data["generationmix"])
mix_df = mix_df.sort_values("perc", ascending=False)
print(mix_df)


# %%
#Cell 4: regional data 
regional_now = get(f"{CARBON}/regional")

data = regional_now["data"]
if isinstance(data, list):
    data = data[0]

regions = data["regions"]
peek(regions[0])

regions_df = pd.json_normalize(regions)
print(regions_df.columns)
print(regions_df[["regionid", "shortname", "intensity.forecast", "intensity.index"]])

# %%
# Cell 5: one full day of history

history = get(f"{CARBON}/intensity/2026-11-20T00:00Z/2026-11-21T00:00Z")

history_df = pd.json_normalize(history["data"])
print(history_df.head())
print(history_df.tail())
print("Number of rows:", len(history_df))

# %%

weather_params = {
    "latitude": 50.80,
    "longitude": -1.09,
    "hourly": "temperature_2m,wind_speed_10m,cloud_cover",
    "past_days": 1,
    "timezone": "UTC",
}

weather = get(WEATHER, params=weather_params)
print(weather.keys())

weather_df = pd.DataFrame(weather["hourly"])
weather_df["time"] = pd.to_datetime(weather_df["time"])
print(weather_df.head())
print(weather_df.dtypes)
# %%
print(weather["hourly_units"])
# %%
