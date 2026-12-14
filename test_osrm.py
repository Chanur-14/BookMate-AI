
import requests

from tools import get_coordinates

source = "Rajahmundry"
destination = "Kakinada"

from_lat, from_lon = get_coordinates(source)
to_lat, to_lon = get_coordinates(destination)

url = (
    "https://router.project-osrm.org/route/v1/driving/"
    f"{from_lon},{from_lat};{to_lon},{to_lat}"
)

params = {
    "overview": "false",
    "alternatives": "true",
    "steps": "false"
}

response = requests.get(url, params=params, timeout=60)
response.raise_for_status()

data = response.json()

print("OSRM Status:", data["code"])

for index, route in enumerate(data.get("routes", []), start=1):
    print(f"\nRoute {index}")
    print("Distance:", round(route["distance"] / 1000, 2), "km")
    print("Duration:", round(route["duration"] / 60, 2), "minutes")

print("\nSnapped locations:")

for waypoint in data.get("waypoints", []):
    print("Name:", waypoint.get("name"))
    print("Coordinates:", waypoint.get("location"))
