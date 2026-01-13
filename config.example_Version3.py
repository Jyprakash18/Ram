# Copy to config.py and set your keys / env values
import os

OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY", "your_openweather_api_key_here")
PORT = int(os.environ.get("PORT", 8000))
CACHE_TTL = int(os.environ.get("CACHE_TTL", 120))  # seconds