
import requests
import time

cities = [
    "Rajahmundry, Andhra Pradesh, India",
    "Kakinada, Andhra Pradesh, India"
]

url = "https://nominatim.openstreetmap.org/search"

headers = {
    "User-Agent": "BookMateAI/1.0 (educational project)"
}

for city in cities:

    params = {
        "q": city,
        "format": "jsonv2",
        "limit": 3,
        "countrycodes": "in"
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=15
    )

    response.raise_for_status()

    results = response.json()

    print(f"\nResults for {city}:")

    for place in results:
        print("Location:", place["display_name"])
        print("Latitude:", place["lat"])
        print("Longitude:", place["lon"])
        print("-" * 40)

    time.sleep(1.1)
