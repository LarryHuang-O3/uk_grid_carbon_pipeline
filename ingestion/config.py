"""
Central configuration for the ingestion (bronze) layer.
All URLs, paths and settings live here, so the rest of the code has no hard-coded values.
"""
from dataclasses import dataclass
from pathlib import Path

# --- Paths ---------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
BRONZE_DIR = PROJECT_ROOT / "data" / "bronze"

# --- Carbon Intensity API ------------------------------------------------
CARBON_BASE_URL = "https://api.carbonintensity.org.uk"

CARBON_DATASETS = {
    "national_intensity": "/intensity/{start}/{end}",
    "generation_mix": "/generation/{start}/{end}",
    "regional_intensity": "/regional/intensity/{start}/{end}",
}

CARBON_MAX_DAYS_PER_REQUEST = 7

# --- Open-Meteo weather API ----------------------------------------------
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_HOURLY_VARIABLES = [
    "temperature_2m",
    "wind_speed_10m",
    "wind_speed_100m",
    "cloud_cover",
    "shortwave_radiation",
]


# --- Regions -------------------------------------------------------------
@dataclass(frozen=True)
class Region:
    region_id: int
    shortname: str
    city: str
    lat: float
    lon: float


# The 14 real regions (IDs 15+ are aggregates such as England - excluded).
REGIONS = [
    Region(1, "North Scotland", "Inverness", 57.48, -4.22),
    Region(2, "South Scotland", "Glasgow", 55.86, -4.25),
    Region(3, "North West England", "Manchester", 53.48, -2.24),
    Region(4, "North East England", "Newcastle", 54.98, -1.61),
    Region(5, "Yorkshire", "Leeds", 53.80, -1.55),
    Region(6, "North Wales & Merseyside", "Liverpool", 53.41, -2.98),
    Region(7, "South Wales", "Cardiff", 51.48, -3.18),
    Region(8, "West Midlands", "Birmingham", 52.49, -1.89),
    Region(9, "East Midlands", "Nottingham", 52.95, -1.15),
    Region(10, "East England", "Cambridge", 52.21, 0.12),
    Region(11, "South West England", "Exeter", 50.72, -3.53),
    Region(12, "South England", "Portsmouth", 50.80, -1.09),
    Region(13, "London", "London", 51.51, -0.13),
    Region(14, "South East England", "Maidstone", 51.27, 0.52),
]