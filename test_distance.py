
import requests

def get_road_distance(source, destination):

    # Get source coordinates
    from_coordinates = get_coordinates(source)

    # Get destination coordinates
    to_coordinates = get_coordinates(destination)

    # Extract longitude and latitude
    from_lat, from_lon = from_coordinates
    to_lat, to_lon = to_coordinates

    # OSRM expects longitude,latitude
    url = (
        f"https://router.project-osrm.org/route/v1/driving/"
        f"{from_lon},{from_lat};{to_lon},{to_lat}"
    )

    response = requests.get(
        url,
        params={"overview": "false"},
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    if data["code"] != "Ok" or not data["routes"]:
        raise ValueError("Could not find a driving route.")

    # Distance is returned in metres
    distance_meters = data["routes"][0]["distance"]

    # Convert metres into kilometres
    distance_km = distance_meters / 1000

    return round(distance_km, 2)


def get_coordinates(city):

    url = "https://nominatim.openstreetmap.org/search"

    params = {
        "q": city,
        "format": "jsonv2",
        "limit": 1
    }

    headers = {
        "User-Agent": "BookMateAI/1.0 (educational project)"
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    if not data:
        raise ValueError(f"Location not found: {city}")

    return float(data[0]["lat"]), float(data[0]["lon"])


# Test
distance = get_road_distance(
    "Rajahmundry",
    "Hyderabad"
)

print("Road Distance:", distance, "KM")
