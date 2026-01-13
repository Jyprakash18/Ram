# Weather Dashboard (FastAPI + OpenWeatherMap)

This is a small weather dashboard built with FastAPI (Python) that fetches data from OpenWeatherMap and displays current weather + short forecast using a simple front-end (Bootstrap + Chart.js).

## Quick start (local)

1. Copy config.example.py to config.py and set your OpenWeather API key:

```bash
cp config.example.py config.py
# set OPENWEATHER_API_KEY in environment or directly in config.py (not recommended for production)
export OPENWEATHER_API_KEY="your_openweather_key"
```

2. Create venv and install:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. Run:

```bash
python app.py
# or
uvicorn app:app --reload
```

Open http://127.0.0.1:8000

## Deploying on Render / Heroku / VPS

- Render: create a Web Service, point to repository, select Dockerfile (or use uvicorn startup command), add OPENWEATHER_API_KEY env var.
- Heroku: push code, set config var OPENWEATHER_API_KEY.
- Docker: build and run the Dockerfile.

## Notes

- Uses a very small in-memory cache. For production, use Redis.
- OpenWeather free tier may have rate limits — consider caching more aggressively.
- To add more features: geolocation, 7-day aggregated forecast (requires OneCall), background job to fetch weather for favorite cities, user accounts, or Telegram integration.

If you want:
- Telegram bot integration (push weather, subscription gating, UPI/razorpay integration) — I can add a bot module that talks to this service
- Render deployment guide with an example `render.yaml`
- More attractive UI or city autosuggest

Tell me which next step you want and I’ll extend it (Telegram bot subscription, payment gating, or add multi-city dashboard).