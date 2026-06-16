import os
import requests
from io import BytesIO
from PIL import Image

BASE_URL = "https://api.openweathermap.org/data/2.5"

def get_api_key() -> str:
    key = os.environ.get("OPENWEATHER_API_KEY")
    if not key or key == "your_api_key_here":
        raise ValueError("Valid OpenWeatherMap API Key not found in environment variables.")
    return key


def get_auto_location() -> dict:
    """
    Uses a free IP geolocation API to determine the user's approximate lat/lon.
    Returns: dict with 'lat', 'lon', 'city'
    """
    try:
        response = requests.get("http://ip-api.com/json/", timeout=5)
        response.raise_for_status()
        data = response.json()
        if data.get("status") == "success":
            return {
                "lat": data.get("lat"),
                "lon": data.get("lon"),
                "city": data.get("city")
            }
        raise ValueError("Could not determine location from IP.")
    except Exception as e:
        raise Exception(f"Geolocation failed: {e}")


def get_current_weather(city: str = None, lat: float = None, lon: float = None) -> dict:
    """
    Fetches the current weather for a given city OR coordinates.
    """
    api_key = get_api_key()
    params = {"appid": api_key, "units": "metric"}
    
    if lat and lon:
        params["lat"] = lat
        params["lon"] = lon
    elif city:
        params["q"] = city
    else:
        raise ValueError("Must provide either city or lat/lon coordinates.")
        
    response = requests.get(f"{BASE_URL}/weather", params=params, timeout=10)
    
    if response.status_code == 404:
        raise ValueError("City not found.")
    
    response.raise_for_status()
    return response.json()


def get_forecast(city: str = None, lat: float = None, lon: float = None) -> dict:
    """
    Fetches the 5-day (3-hour interval) forecast for a given city OR coordinates.
    """
    api_key = get_api_key()
    params = {"appid": api_key, "units": "metric"}
    
    if lat and lon:
        params["lat"] = lat
        params["lon"] = lon
    elif city:
        params["q"] = city
    else:
        raise ValueError("Must provide either city or lat/lon coordinates.")
        
    response = requests.get(f"{BASE_URL}/forecast", params=params, timeout=10)
    
    if response.status_code == 404:
        raise ValueError("City not found.")
        
    response.raise_for_status()
    return response.json()


def get_weather_icon(icon_code: str) -> Image.Image:
    """
    Downloads the weather icon from OpenWeatherMap as a PIL Image.
    """
    url = f"https://openweathermap.org/img/wn/{icon_code}@2x.png"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        # Open the image from bytes
        return Image.open(BytesIO(response.content))
    except Exception:
        # Fallback empty or default image could be generated here if desired
        return Image.new('RGBA', (100, 100), (0, 0, 0, 0))
