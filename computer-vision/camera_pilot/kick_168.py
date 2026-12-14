def count_moves(events):
    counts = {"in": 0, "out": 0}
    for e in events:
        move = e["move"]
        if move == "in" or move == "out":
            counts[move] = counts[move] + 1
    return counts


events = [{"move": "in"}, {"move": "out"}, {"move": "in"}, {"move": "inn"}]
print(count_moves(events))

