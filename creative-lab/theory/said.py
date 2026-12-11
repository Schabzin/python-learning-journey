from datetime import date


def clean_id(raw):
    """Keep digits only: '800101 5004 088' -> '8001015004088'."""
    return "".join(ch for ch in raw if ch.isdigit())


def luhn_ok(number):
    """From the RIGHT: double every 2nd digit (minus 9 if over 9); the total must end in 0."""
    total = 0
    for i, ch in enumerate(reversed(number)):
        d = int(ch)
        if i % 2 == 1:
            d = d * 2
            if d > 9:
                d = d - 9
        total = total + d
    return total % 10 == 0

def birth_date(id_no, today):
    """First 6 digits = YYMMDD. None if it is not a real date."""
    yy, mm, dd = int(id_no[0:2]), int(id_no[2:4]), int(id_no[4:6])
    century = 2000 if yy <= today.year % 100 else 1900
    try:
        return date(century + yy, mm, dd)
    except ValueError:
        return None

def id_problem(raw, today):
    """Gates IN ORDER (Theory #6). A plain reason, or None if it passes."""
    id_no = clean_id(raw)
    if len(id_no) != 13:
        return f"must be 13 digits, got {len(id_no)}"
    if birth_date(id_no, today) is None:
        return "first 6 digits are not a real date of birth"
    if not luhn_ok(id_no):
        return "check digits is wrong - probably a typing mistake"
    return None

def typos_caught(id_no):
    """Change ONE digit at a time to every other digit: how many does Luhn catch?"""
    caught = total = 0
    for pos in range(len(id_no)):
        for d in "0123456789":
            if d == id_no[pos]:
                continue
            total += 1
            wrong = id_no[:pos] + d + id_no[pos + 1:]
            if not luhn_ok(wrong):
                caught += 1
    return caught, total


def swaps_caught(id_no):
    """Swap each pair of NEIGHBOURS: how many does Luhn catch?"""
    caught = total = 0
    for pos in range(len(id_no) - 1):
        a, b = id_no[pos], id_no[pos + 1]
        if a == b:
            continue
        total += 1
        wrong = id_no[:pos] + b + a + id_no[pos + 2:]
        if not luhn_ok(wrong):
            caught += 1
    return caught, total


if __name__ == "__main__":
    today = date(2026, 12, 11)
    for raw in ["800101 5004 088", "8001015004087", "8013015004088", "80010150040"]:
        print(raw, "->", id_problem(raw, today) or "OK")
    print("typos:", typos_caught("8001015004088"))
    print("swaps:", swaps_caught("8001015004088"))
    print("swaps with 0 next to 9:", swaps_caught("9002095001084"))