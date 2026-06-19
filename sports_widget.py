import datetime
import os
import sys
import requests
from dotenv import load_dotenv
from events_calendar import get_upcoming_events

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
WINDY_API_KEY = os.getenv("WINDY_API_KEY", "")
WINDY_URL = "https://api.windy.com/api/point-forecast/v2"
LAT = 19.2869
LON = -81.3674

WEATHER_ICONS = {
    "rain": "🌧️",
    "snow": "❄️",
    "wind": "💨",
    "clear": "☀️",
    "clouds": "⛅",
}

DAYS_PT = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]


def _fetch_windy() -> dict:
    # Fetch weather data (wind, temp, precipitation type)
    weather_payload = {
        "lat": LAT,
        "lon": LON,
        "model": "gfs",
        "parameters": ["wind", "windGust", "ptype", "temp"],
        "levels": ["surface"],
        "key": WINDY_API_KEY,
    }
    response = requests.post(WINDY_URL, json=weather_payload, timeout=10)
    response.raise_for_status()
    data = response.json()

    # Fetch wave data separately using gfsWave model
    wave_payload = {
        "lat": LAT,
        "lon": LON,
        "model": "gfsWave",
        "parameters": ["waves"],
        "levels": ["surface"],
        "key": WINDY_API_KEY,
    }
    wave_response = requests.post(WINDY_URL, json=wave_payload, timeout=10)
    if wave_response.status_code == 200:
        wave_data = wave_response.json()
        # Merge wave heights into main data (align by timestamp)
        wave_ts = wave_data.get("ts", [])
        wave_heights = wave_data.get("waves_height-surface", [])
        main_ts = data.get("ts", [])
        wave_map = dict(zip(wave_ts, wave_heights))
        data["waves_height-surface"] = [wave_map.get(ts, 0) for ts in main_ts]

    return data


def _kmh(ms: float) -> float:
    return round(ms * 3.6, 1)


def _aggregate_days(data: dict) -> list:
    """Aggregate hourly Windy data into daily summaries for 7 days."""
    timestamps = data.get("ts", [])
    wind_u = data.get("wind_u-surface", [])
    wind_v = data.get("wind_v-surface", [])
    waves = data.get("waves_height-surface", [0] * len(timestamps))
    ptype = data.get("ptype-surface", [0] * len(timestamps))
    temp = data.get("temp-surface", [])

    today = datetime.date.today()
    days = {}

    for i, ts in enumerate(timestamps):
        dt = datetime.datetime.fromtimestamp(ts / 1000, tz=datetime.timezone.utc)
        day = dt.date()
        if day < today or (day - today).days >= 7:
            continue
        if day not in days:
            days[day] = {"wind_speeds": [], "wave_heights": [], "rain_counts": 0, "total": 0, "temps": []}
        speed_ms = (wind_u[i] ** 2 + wind_v[i] ** 2) ** 0.5 if i < len(wind_u) else 0
        days[day]["wind_speeds"].append(_kmh(speed_ms))
        days[day]["wave_heights"].append(waves[i] if i < len(waves) else 0)
        days[day]["rain_counts"] += 1 if (ptype[i] > 0 if i < len(ptype) else False) else 0
        days[day]["total"] += 1
        if i < len(temp):
            days[day]["temps"].append(temp[i] - 273.15)

    result = []
    for offset in range(7):
        day = today + datetime.timedelta(days=offset)
        d = days.get(day, {})
        wind_speeds = d.get("wind_speeds", [0])
        wave_heights = d.get("wave_heights", [0])
        total = d.get("total", 1) or 1
        rain_pct = round(d.get("rain_counts", 0) / total * 100)
        wind_max = round(max(wind_speeds), 1)
        wave_avg = round(sum(wave_heights) / len(wave_heights), 2)
        temp_max = round(max(d.get("temps", [29])))

        if rain_pct > 50:
            icon = "🌧️"
        elif wind_max > 25:
            icon = "💨"
        elif rain_pct > 20:
            icon = "⛅"
        else:
            icon = "☀️"

        result.append({
            "date": day,
            "day_name": DAYS_PT[day.weekday()],
            "is_weekend": day.weekday() >= 5,
            "temp_max": temp_max,
            "wind_kmh": wind_max,
            "wave_height": wave_avg,
            "rain_pct": rain_pct,
            "weather_icon": icon,
        })
    return result


def _recommend_sports(day: dict) -> list:
    sports = []
    wind = day["wind_kmh"]
    waves = day["wave_height"]
    rain = day["rain_pct"]
    weekend = day["is_weekend"]

    # Weekend-only sports
    if weekend:
        if 18 <= wind <= 35 and rain <= 50:
            sports.append("🪁 Kitesurf")
        if waves <= 0.5 and rain <= 30:
            sports.append("🤿 Mergulho")
        if waves <= 0.3 and wind <= 20:
            sports.append("🏄 Wakeboard")

    # Any-day sports
    if rain <= 40 and wind <= 25:
        sports.append("🏃 Corrida")
    if rain <= 40 and wind <= 30:
        sports.append("🚴 Pedal")
    if waves <= 0.8 and rain <= 50:
        sports.append("🏊 Natação")

    return sports


def _build_alerts(forecast: list, upcoming_events: list) -> list:
    alerts = []

    # Kitesurf alert — any day this week with ideal wind
    kite_days = [d for d in forecast if d["is_weekend"] and 18 <= d["wind_kmh"] <= 35 and d["rain_pct"] <= 50]
    if kite_days:
        best = max(kite_days, key=lambda d: d["wind_kmh"])
        alerts.append(f"🪁 Vento {best['wind_kmh']} km/h previsto {best['day_name']} — condições de kitesurf em Barkers!")

    # Dive/wakeboard alert — calm sea on weekend
    calm_weekends = [d for d in forecast if d["is_weekend"] and d["wave_height"] <= 0.5]
    if calm_weekends:
        day = calm_weekends[0]
        alerts.append(f"🤿 Mar calmo no {day['day_name']} — ótimo para mergulho ou wakeboard!")

    # Only alert on events within 30 days
    for event in upcoming_events:
        if event["days_away"] <= 30:
            alerts.append(f"🏆 {event['name']} em {event['days_away']} dias — {event['url']}")

    return alerts


def get_sports_data() -> dict:
    raw = _fetch_windy()
    forecast = _aggregate_days(raw)
    for day in forecast:
        day["sports"] = _recommend_sports(day)
    # Convert date to ISO string for JSON serialization
    for day in forecast:
        day["date"] = day["date"].isoformat()
    upcoming = get_upcoming_events(90)
    alerts = _build_alerts(forecast, upcoming)
    return {
        "forecast": forecast,
        "alerts": alerts,
        "upcoming_events": upcoming,
    }


if __name__ == "__main__":
    # Ensure UTF-8 output on Windows for emoji support
    if sys.stdout.encoding != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8")
    data = get_sports_data()
    print("=== ALERTAS ===")
    for a in data["alerts"]:
        print(" ", a)
    print("\n=== PREVISÃO 7 DIAS ===")
    for d in data["forecast"]:
        we = " [FDS]" if d["is_weekend"] else ""
        print(f"  {d['day_name']} {d['date']}{we}: {d['weather_icon']} {d['temp_max']}°C  💨{d['wind_kmh']}km/h  🌊{d['wave_height']}m  🌧{d['rain_pct']}%")
        print(f"    → {', '.join(d['sports']) if d['sports'] else 'Sem recomendação'}")
