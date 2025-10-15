import requests
import datetime
import json
import os

from typing import Dict, Any, TextIO, Optional


CACHE_FILE = "weather_cache.json"


def load_cache() -> Dict[str, Any]:

    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r", encoding="utf-8") as f:  # type: TextIO
            return json.load(f)
    return {}


def save_cache(cache: Dict[str, Any]) -> None:

    with open(CACHE_FILE, "w", encoding="utf-8") as f:  # type: TextIO
        json.dump(cache, f, indent=4)


def get_weather(lat: str, lon: str, date: str) -> Optional[float]:

    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}&daily=precipitation_sum&"
        f"timezone=Europe%2FLondon&start_date={date}&end_date={date}"
    )

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        precipitation = data.get("daily", {}).get("precipitation_sum", [None])[0]
        return precipitation
    except requests.RequestException as e:
        print("Network or API error:", e)
    except Exception as e:
        print("Unexpected error:", e)
    return None


def precipitation_status(value: Optional[float]) -> str:

    if value is None or value < 0:
        return "I don't know"
    elif value == 0:
        return "It will not rain"
    else:
        return f"It will rain ({value} mm)"


def main() -> None:
    cache = load_cache()

    user_date = input("Enter a date (YYYY-mm-dd) or leave empty for tomorrow: ").strip()
    if not user_date:
        tomorrow = datetime.date.today() + datetime.timedelta(days=1)
        user_date = tomorrow.isoformat()

    try:
        datetime.datetime.strptime(user_date, "%Y-%m-%d")
    except ValueError:
        print("Invalid date format. Please use YYYY-mm-dd.")
        return

    lat = input("Enter latitude (e.g., 51.5074): ").strip()
    lon = input("Enter longitude (e.g., -0.1278): ").strip()

    key = f"{user_date}_{lat}_{lon}"

    if key in cache:
        precip = cache[key]
        print("Retrieved from cache:", precipitation_status(precip))
    else:
        precip = get_weather(lat, lon, user_date)
        print(precipitation_status(precip))
        cache[key] = precip
        save_cache(cache)

if __name__ == "__main__":
    main()
