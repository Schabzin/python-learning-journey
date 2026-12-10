import sys
from card import make_card
from qr_make import read_qr


def print_check(codes, allowed):
    """Make every card and list every problem. Empty list = safe to print."""
    problems = []
    for code in codes:
        if code not in allowed:
            problems.append(f"{code}: not in the allowed list - every scan would fail")
            continue
        filename = f"card_{code}.png"
        link = make_card(code, "Specials on WhatsApp", filename)
        if read_qr(filename) != link:
            problems.append(f"{code}: card does not read back")
    return problems


if __name__ == "__main__":
    sys.path.insert(0, "../day164")
    from golinks import LINKS
    codes = ["FB1", "TT1", "WA1", "P5"]
    problems = print_check(codes, LINKS)
    if problems:
        print("DO NOT PRINT:")
        for p in problems:
            print(" -", p)
    else:
        print("All cards checked - safe to print")