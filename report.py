from openpyxl import Workbook


def write_excel(rows, filename):
    # Create a new, empty Excel file and take its first sheet
    wb = Workbook()
    ws = wb.active

    # Header row
    ws.append(["Item", "Layer", "Quantity", "Unit"])

    # One Excel row per item
    for row in rows:
        ws.append([row["item"], row["layer"], row["quantity"], row["unit"]])

    # Save to disk and tell the caller where it went
    wb.save(filename)
    return "Saved " + filename


if __name__ == "__main__":
    rows = [
        {"item": "Wall", "layer": "DUVAR", "quantity": 44.0, "unit": "m"},
        {"item": "Door", "layer": "KAPI", "quantity": 1.0, "unit": "m"},
    ]
    print(write_excel(rows, "test_report.xlsx"))
