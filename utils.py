import json
import os
from datetime import datetime

USER_DATA_FILE = "user_data.json"

def load_user_data() -> dict:
    """Loads user data (history, favorites) from local JSON file."""
    if not os.path.exists(USER_DATA_FILE):
        return {"history": [], "favorites": []}
    
    try:
        with open(USER_DATA_FILE, "r") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {"history": [], "favorites": []}

def save_user_data(data: dict) -> None:
    """Saves user data to local JSON file."""
    with open(USER_DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def add_to_history(city: str) -> dict:
    """Adds a city to history, keeping max 10 recent searches."""
    city = city.strip().title()
    data = load_user_data()
    
    if city in data["history"]:
        data["history"].remove(city)
        
    data["history"].insert(0, city)
    data["history"] = data["history"][:10]  # Keep only top 10
    
    save_user_data(data)
    return data

def toggle_favorite(city: str) -> dict:
    """Toggles a city in the favorites list."""
    city = city.strip().title()
    data = load_user_data()
    
    if city in data["favorites"]:
        data["favorites"].remove(city)
    else:
        data["favorites"].append(city)
        
    save_user_data(data)
    return data

def process_forecast_data(raw_data: dict) -> list:
    """
    OpenWeatherMap returns 3-hour interval data for 5 days.
    This function extracts one forecast reading per day (e.g., near midday).
    """
    daily_forecasts = {}
    
    if "list" not in raw_data:
        return []
        
    for item in raw_data["list"]:
        # The dt_txt format is 'YYYY-MM-DD HH:MM:SS'
        dt_txt = item["dt_txt"]
        date_str = dt_txt.split(" ")[0]
        time_str = dt_txt.split(" ")[1]
        
        # Prefer the midday reading if available, otherwise just use the first seen for that day
        if date_str not in daily_forecasts:
            daily_forecasts[date_str] = item
        elif time_str == "12:00:00":
            daily_forecasts[date_str] = item
            
    # Convert into a sorted list and keep only up to 5 days
    sorted_dates = sorted(daily_forecasts.keys())
    # We might skip today if we only want "future" days, but let's just grab the next 5 days
    forecast_list = [daily_forecasts[d] for d in sorted_dates[:5]]
    
    return forecast_list

def format_timestamp(timestamp: int) -> str:
    """Format unix timestamp to readable string"""
    import datetime
    dt = datetime.datetime.fromtimestamp(timestamp)
    return dt.strftime('%Y-%m-%d %H:%M')
