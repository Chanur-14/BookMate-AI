from tools import check_availability

result = check_availability.invoke({
    "transport_type": "bus",
    "seats": 2
})

print(result)