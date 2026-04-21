import requests
from datetime import datetime

API_KEY = "7a05f789a6cad5eff1b103c175784f3a"
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

WEATHER_ICONS = {
    "clear": "☀️", "clouds": "☁️", "rain": "🌧️", "drizzle": "🌦️",
    "thunderstorm": "⛈️", "snow": "❄️", "mist": "🌫️", "fog": "🌫️",
    "haze": "🌫️", "smoke": "🌫️", "dust": "🌪️", "tornado": "🌪️",
}

def get_weather_icon(description: str) -> str:
    for key, icon in WEATHER_ICONS.items():
        if key in description.lower():
            return icon
    return "🌡️"

def c_to_f(c: float) -> float:
    return round(c * 9 / 5 + 32, 1)

def get_wind_direction(deg: int) -> str:
    directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return directions[round(deg / 45) % 8]

def fetch_weather(city: str) -> dict:
    params = {"q": city, "appid": API_KEY, "units": "metric"}
    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
        data = response.json()
        if response.status_code == 401:
            raise ValueError("Invalid API key.")
        elif response.status_code == 404:
            raise ValueError(f"City '{city}' not found. Check spelling and try again.")
        elif response.status_code != 200:
            raise ValueError(f"API error {response.status_code}: {data.get('message', 'Unknown error')}")
        return data
    except requests.exceptions.ConnectionError:
        raise ConnectionError("No internet connection. Check your network and try again.")
    except requests.exceptions.Timeout:
        raise TimeoutError("Request timed out. Try again later.")

def display_weather(data: dict) -> None:
    city_name   = data["name"]
    country     = data["sys"]["country"]
    description = data["weather"][0]["description"].capitalize()
    icon        = get_weather_icon(description)

    temp        = data["main"]["temp"]
    feels_like  = data["main"]["feels_like"]
    temp_min    = data["main"]["temp_min"]
    temp_max    = data["main"]["temp_max"]
    humidity    = data["main"]["humidity"]
    pressure    = data["main"]["pressure"]
    visibility  = data.get("visibility", 0) / 1000  # m → km

    wind_speed  = data["wind"]["speed"] * 3.6        # m/s → km/h
    wind_dir    = get_wind_direction(data["wind"].get("deg", 0))
    wind_gust   = data["wind"].get("gust", 0) * 3.6

    sunrise     = datetime.fromtimestamp(data["sys"]["sunrise"]).strftime("%H:%M")
    sunset      = datetime.fromtimestamp(data["sys"]["sunset"]).strftime("%H:%M")
    local_time  = datetime.now().strftime("%A, %b %d  %H:%M")

    WIDTH = 52
    line  = "─" * WIDTH

    print(f"\n┌{line}┐")
    print(f"│{'  📍 ' + city_name + ', ' + country:^{WIDTH}}│")
    print(f"│{'  🕐 ' + local_time:^{WIDTH}}│")
    print(f"├{line}┤")
    print(f"│  {icon}  {description:<{WIDTH - 5}}│")
    print(f"│                                                    │")
    print(f"│  🌡️  Temperature   {temp:>6.1f}°C  ({c_to_f(temp):>5.1f}°F)        │")
    print(f"│  🤔  Feels like    {feels_like:>6.1f}°C  ({c_to_f(feels_like):>5.1f}°F)        │")
    print(f"│  🔼  High          {temp_max:>6.1f}°C  ({c_to_f(temp_max):>5.1f}°F)        │")
    print(f"│  🔽  Low           {temp_min:>6.1f}°C  ({c_to_f(temp_min):>5.1f}°F)        │")
    print(f"├{line}┤")
    print(f"│  💧  Humidity       {humidity}%                             │")
    print(f"│  🔵  Pressure       {pressure} hPa                         │")
    print(f"│  👁️   Visibility     {visibility:.1f} km                           │")
    print(f"│  💨  Wind           {wind_speed:.1f} km/h {wind_dir}  (gusts {wind_gust:.1f} km/h)   │")
    print(f"├{line}┤")
    print(f"│  🌅  Sunrise   {sunrise}        🌇  Sunset   {sunset}        │")
    print(f"└{line}┘")

def main() -> None:
    print("\n╔══════════════════════════════╗")
    print("║     🌍  Weather Lookup       ║")
    print("╚══════════════════════════════╝")

    while True:
        city = input("\nEnter city name (or 'q' to quit): ").strip()
        if city.lower() in ("q", "quit", "exit"):
            print("Goodbye! 👋")
            break
        if not city:
            print("⚠️  Please enter a city name.")
            continue
        try:
            data = fetch_weather(city)
            display_weather(data)
        except (ValueError, ConnectionError, TimeoutError) as e:
            print(f"\n❌  {e}")

        again = input("\nLook up another city? (y/n): ").strip().lower()
        if again != "y":
            print("Goodbye! 👋")
            break

if __name__ == "__main__":
    main()