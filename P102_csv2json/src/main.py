import csv
import json
from pathlib import Path


def main():
    activity_dir = Path(__file__).resolve().parents[1]
    input_file = activity_dir / "data" / "drivers.csv"
    submission_dir = activity_dir / "submission"
    submission_dir.mkdir(parents=True, exist_ok=True)
    output_file = submission_dir / "drivers.json"

    fields = ("driverId", "name", "certified", "wage-plan")
    with open(input_file, "r", encoding="utf-8", newline="") as file:
        records = [
            {field: row[field] for field in fields}
            for row in csv.DictReader(file)
        ]

    output_file.write_text(
        json.dumps(records, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
