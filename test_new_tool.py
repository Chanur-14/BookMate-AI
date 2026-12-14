
from tools import calculate_fare

fare = calculate_fare.invoke({
    "transport_type": "bus",
    "source": "Rajahmundry",
    "destination": "Jangareddygudem",
    "seats": 1
})

print("Estimated Fare: ₹", fare)
