from golinks import clicks_by_code, sales_by_code, report

BOOKINGS = {"FB1": 1, "WA1": 1}

for line in report(clicks_by_code(), sales_by_code()):
    print(line)