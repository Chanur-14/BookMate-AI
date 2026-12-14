from tools import calculate_fare

result = calculate_fare.invoke({
    "transport_type": "bus",
    "seats": 2
})

print("Total Fare: ₹", result)