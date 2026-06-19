import requests

CITIES = {
    "Cayman Islands": {"lat": 19.2869, "lon": -81.3674, "timezone": "America/Cayman"},
    "São Paulo":      {"lat": -23.5505, "lon": -46.6333, "timezone": "America/Sao_Paulo"},
}

# Map weather codes to plain descriptions
WEATHER_DESCRIPTIONS = {
    0: "Clear sky",
    1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Foggy", 48: "Icy fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    80: "Light showers", 81: "Showers", 82: "Heavy showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail",
}

def get_weather_for(city_name, city):
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={city['lat']}&longitude={city['lon']}"
        "&current=temperature_2m,apparent_temperature,relative_humidity_2m,"
        "weather_code,wind_speed_10m"
        f"&temperature_unit=celsius&wind_speed_unit=kmh"
        f"&timezone={city['timezone'].replace('/', '%2F')}"
    )

    response = requests.get(url)
    data = response.json()
    current = data["current"]

    code = current["weather_code"]
    description = WEATHER_DESCRIPTIONS.get(code, "Unknown conditions")
    temp = current["temperature_2m"]
    feels_like = current["apparent_temperature"]
    humidity = current["relative_humidity_2m"]
    wind = current["wind_speed_10m"]

    print("=" * 40)
    print(f"  {city_name.upper()} WEATHER")
    print("=" * 40)
    print(f"  {description}")
    print(f"  Temperature : {temp}°C  (feels like {feels_like}°C)")
    print(f"  Humidity    : {humidity}%")
    print(f"  Wind        : {wind} km/h")
    print("=" * 40)

def get_weather():
    for city_name, city in CITIES.items():
        get_weather_for(city_name, city)

if __name__ == "__main__":
    get_weather()
