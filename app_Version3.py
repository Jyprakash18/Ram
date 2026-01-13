from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import aiohttp
import asyncio
import os
import time
from typing import Dict, Any
from config import OPENWEATHER_API_KEY, CACHE_TTL, PORT

app = FastAPI(title="Weather Dashboard")

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Simple in-memory cache: { cache_key: (expiry_ts, data) }
_cache: Dict[str, Any] = {}
_cache_lock = asyncio.Lock()


async def cache_get(key: str):
    async with _cache_lock:
        entry = _cache.get(key)
        if not entry:
            return None
        expiry, data = entry
        if time.time() > expiry:
            del _cache[key]
            return None
        return data


async def cache_set(key: str, data: Any, ttl: int = CACHE_TTL):
    async with _cache_lock:
        _cache[key] = (time.time() + ttl, data)


async def fetch_json(session: aiohttp.ClientSession, url: str, params: dict):
    async with session.get(url, params=params) as resp:
        if resp.status != 200:
            raise HTTPException(status_code=resp.status, detail=f"Upstream API error: {await resp.text()}")
        return await resp.json()


async def get_weather_data(city: str):
    key = f"weather::{city.lower()}"
    cached = await cache_get(key)
    if cached:
        return cached

    async with aiohttp.ClientSession() as session:
        # 1) Current weather
        current_url = "https://api.openweathermap.org/data/2.5/weather"
        current_params = {"q": city, "appid": OPENWEATHER_API_KEY, "units": "metric"}
        current = await fetch_json(session, current_url, current_params)

        # extract lat/lon for forecast
        lat = current.get("coord", {}).get("lat")
        lon = current.get("coord", {}).get("lon")

        forecast = None
        if lat is not None and lon is not None:
            # 2) 5-day / 3-hour forecast endpoint
            forecast_url = "https://api.openweathermap.org/data/2.5/forecast"
            forecast_params = {"lat": lat, "lon": lon, "appid": OPENWEATHER_API_KEY, "units": "metric", "cnt": 24}
            # using cnt=24 to get ~3 days of 3-hour entries (24 entries covers 72 hours)
            forecast = await fetch_json(session, forecast_url, forecast_params)
        else:
            # If no coord, try forecast by city name
            forecast_url = "https://api.openweathermap.org/data/2.5/forecast"
            forecast_params = {"q": city, "appid": OPENWEATHER_API_KEY, "units": "metric", "cnt": 24}
            forecast = await fetch_json(session, forecast_url, forecast_params)

    # Build a compact structured response for the frontend
    result = {
        "city": {
            "name": current.get("name"),
            "country": current.get("sys", {}).get("country"),
            "lat": lat,
            "lon": lon,
        },
        "current": {
            "temp": current.get("main", {}).get("temp"),
            "feels_like": current.get("main", {}).get("feels_like"),
            "humidity": current.get("main", {}).get("humidity"),
            "pressure": current.get("main", {}).get("pressure"),
            "wind_speed": current.get("wind", {}).get("speed"),
            "description": current.get("weather", [{}])[0].get("description", "").title(),
            "icon": current.get("weather", [{}])[0].get("icon"),
        },
        "forecast": [],
    }

    # Parse forecast list (3-hour intervals)
    if forecast and "list" in forecast:
        for item in forecast["list"]:
            dt = item["dt"]
            temp = item["main"]["temp"]
            desc = item["weather"][0]["description"].title()
            icon = item["weather"][0]["icon"]
            result["forecast"].append({"dt": dt, "temp": temp, "description": desc, "icon": icon})

    await cache_set(key, result)
    return result


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    # default city shown on page load
    return templates.TemplateResponse("index.html", {"request": request, "default_city": "New Delhi"})


@app.get("/api/weather")
async def api_weather(city: str):
    if not city:
        raise HTTPException(status_code=400, detail="city query parameter is required")
    try:
        data = await get_weather_data(city)
        return JSONResponse(content=data)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=PORT, reload=True)