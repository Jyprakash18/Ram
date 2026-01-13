# Copy to config.py and set your keys / env values
import os

OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY", "83e4f16d24b3cd7a26889906bb3f5eff")
PORT = int(os.environ.get("PORT", 8000))
CACHE_TTL = int(os.environ.get("CACHE_TTL", 120))  # seconds
