
def calculate_bus_fare(distance_km, seats):

    rate_per_km = 2

    total_fare = distance_km * rate_per_km * seats

    return round(total_fare, 2)


# Test
distance = 375.74
seats = 2

fare = calculate_bus_fare(distance, seats)

print("Distance:", distance, "KM")
print("Seats:", seats)
print("Estimated Fare: ₹", fare)
