
import requests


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


def get_road_distance(source, destination):

    from_lat, from_lon = get_coordinates(source)
    to_lat, to_lon = get_coordinates(destination)

    url = (
        "https://router.project-osrm.org/route/v1/driving/"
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
        raise ValueError("Driving route not found.")

    distance_meters = data["routes"][0]["distance"]

    return round(distance_meters / 1000, 2)


def calculate_bus_fare(distance_km, seats):

    rate_per_km = 2

    return round(distance_km * rate_per_km * seats, 2)


# Passenger details
source = input("Enter source: ")
destination = input("Enter destination: ")
seats = int(input("Enter number of seats: "))

# Calculate
distance = get_road_distance(source, destination)

fare = calculate_bus_fare(distance, seats)

# Display
print("\n========== BOOKMATE AI ==========")
print("Source:", source)
print("Destination:", destination)
print("Road Distance:", distance, "KM")
print("Seats:", seats)
print("Estimated Fare: ₹", fare)
print("=================================")
