def count_waiting(orders):
    count = 0 # count starts at 0
    for o in orders:  # walk o through orders
        if o["status"] == "ready":
            count = count + 1
    return count
orders = [
    {"no": 21, "status": "ready"},
    {"no": 22, "status": "preparing"},
    {"no": 23, "status": "ready"},
    {"no": 24, "status": "collected"}
]
print(count_waiting(orders))