import csv
from pathlib import Path

def load_rows(filename):
    rows = []
    with open(filename, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows

if __name__ == "__main__":
    path = Path(__file__).parent.parent / "data" / "source.csv"
    data = load_rows(path)
    print("Прочитано строк:", len(data))
    print("Первая строка:", data[0]["title"], data[0]["release_date"])