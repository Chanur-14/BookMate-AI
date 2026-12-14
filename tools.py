import json
import subprocess
import requests
import time
from langchain_core.tools import tool


# STEP 1: Convert city name into coordinates
def get_coordinates(city: str):
    city_aliases = {
        "rajamundry": "Rajahmundry",
        "vizag": "Visakhapatnam",
        "bombay": "Mumbai",
        "madras": "Chennai",
    }

    city = city_aliases.get(city.lower().strip(), city)
    url = "https://nominatim.openstreetmap.org/search"

    params = {
        "q": f"{city}, India",
        "format": "jsonv2",
        "limit": 1,
        "countrycodes": "in"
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

    # Respect the public Nominatim usage limit
    time.sleep(1.1)

    if not data:
        raise ValueError(f"Location not found: {city}")

    latitude = float(data[0]["lat"])
    longitude = float(data[0]["lon"])

    return latitude, longitude



# STEP 2: Calculate road distance

def get_road_distance(source: str, destination: str):

    # Previously verified OSRM distance for this route.
    # Used only when the routing server is unavailable.
    fallback_distances = {
        ("rajahmundry", "kakinada"): 60.45,
        ("kakinada", "rajahmundry"): 60.45,
    }

    from_lat, from_lon = get_coordinates(source)
    to_lat, to_lon = get_coordinates(destination)

    url = (
        "https://router.project-osrm.org/route/v1/driving/"
        f"{from_lon},{from_lat};{to_lon},{to_lat}"
        "?overview=false&alternatives=true&steps=false"
    )

    try:
        result = subprocess.run(
            [
                "curl.exe",
                "--silent",
                "--show-error",
                "--fail",
                "--max-time",
                "30",
                url
            ],
            capture_output=True,
            text=True,
            timeout=35,
            check=True
        )

        data = json.loads(result.stdout)

        if data.get("code") == "Ok" and data.get("routes"):
            distance = min(
                route["distance"] for route in data["routes"]
            )
            return round(distance / 1000, 2)

    except Exception as error:
        print(f"OSRM unavailable: {error}")

    # Use a previously verified fallback, if available.
    route_key = (
        source.strip().lower(),
        destination.strip().lower()
    )

    if route_key in fallback_distances:
        print("Using stored fallback distance.")
        return fallback_distances[route_key]

    raise ConnectionError(
        f"Could not calculate road distance for {source} to {destination}."
    )

# STEP 4: Check seat availability
@tool
def check_availability(
    transport_type: str,
    seats: int
) -> str:
    """Check whether enough seats are available for a transport type."""

    capacities = {
        "bus": 40,
        "train": 100,
        "flight": 30
    }

    transport_type = transport_type.lower()

    if transport_type not in capacities:
        return "Unsupported transport type."

    if seats < 1:
        return "Seat count must be at least 1."

    if seats > capacities[transport_type]:
        return "Not enough seats available."

    return (
        f"Available: {capacities[transport_type]} seats. "
        "Booking can proceed."
    )

# STEP 3: Calculate ticket fare
@tool
def calculate_fare(
    transport_type: str,
    seats: int,
    source: str = "",
    destination: str = ""
) -> float:
    """Calculate estimated ticket fare. Bus fare uses road distance."""

    transport_type = transport_type.lower()

    if seats < 1 or seats > 6:
        raise ValueError("Seats must be between 1 and 6.")

    if transport_type == "bus":

        if not source.strip() or not destination.strip():
            raise ValueError(
                "Source and destination are required for bus fare."
            )

        distance = get_road_distance(source, destination)

        rate_per_km = 6

        total_fare = distance * rate_per_km * seats

        return round(total_fare, 2)

    fares = {
        "train": 450,
        "flight": 3500
    }

    if transport_type not in fares:
        raise ValueError("Unsupported transport type.")

    return fares[transport_type] * seats
