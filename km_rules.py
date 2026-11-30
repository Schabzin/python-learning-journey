"""km_rules.py - the door check for odometer readings (no Flask, no database)."""

MAX_ODOMETER_KM = 1_500_000
MAX_JUMP_KM = 5_000


def parse_km(text):
    cleaned = text.strip().replace(",", "").replace(" ", "")
    if not cleaned.isdigit():
        return None
    return int(cleaned)


def km_problem(current_km, text):
    new_km = parse_km(text)
    if new_km is None:
        return "Enter the odometer as a whole number, e.g. 98700."
    if new_km > MAX_ODOMETER_KM:
        return f"{new_km:,} km is too high for an odometer. Check for an extra digit."
    if current_km is None:
        return None
    if new_km < current_km:
        return (f"The odometer can't go backwards: it was {current_km:,} km, "
                f"you entered {new_km:,} km.")
    jump = new_km - current_km
    if jump > MAX_JUMP_KM:
        return(f"That's {jump:,} km more than the last reading ({current_km:,} km). "
               f"Please check the number.")
    return None