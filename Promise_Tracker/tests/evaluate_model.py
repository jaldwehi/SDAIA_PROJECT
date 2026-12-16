
import sys
import json
import csv
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.gemini_extractor import extract_commitment

DATA_PATH = PROJECT_ROOT / "data" / "synthetic_dataset.json"
OUTPUT_PATH = PROJECT_ROOT / "tests" / "validation_results.csv"

FIELDS = ["category", "owner", "deadline", "condition"]

# Load dataset
with open(DATA_PATH, "r", encoding="utf-8") as file:
    dataset = json.load(file)

# Select validation records only
records = [
    record for record in dataset["records"]
    if record["split"] == "validation"
]

results = []

print(f"Evaluating {len(records)} validation conversations...\n")

for index, record in enumerate(records, start=1):

    predicted = None
    error_message = ""

    # Retry temporary Gemini API errors
    for attempt in range(3):
        try:
            predicted = extract_commitment(record["conversation"])
            break

        except Exception as error:
            error_message = str(error)

            if (
                ("503" in error_message or "UNAVAILABLE" in error_message)
                and attempt < 2
            ):
                print(
                    f"Retrying {record['id']}... "
                    f"({attempt + 1}/3)"
                )
                time.sleep(10)
            else:
                break

    # Handle API failure without crashing
    if predicted is None:
        print(f"[{index}/{len(records)}] {record['id']}: API ERROR")

        results.append({
            "id": record["id"],
            "conversation": record["conversation"],
            "all_correct": False,
            "error": error_message
        })

        continue

    expected = record["expected"]

    row = {
        "id": record["id"],
        "conversation": record["conversation"]
    }

    # Compare valid reference fields
    for field in FIELDS:

        expected_value = expected.get(field)
        predicted_value = predicted.get(field)

        # Normalize NONE and null as equivalent
        if field == "owner":
            expected_normalized = (
                "NONE" if expected_value in [None, "NONE"]
                else str(expected_value).strip().upper()
            )

            predicted_normalized = (
                "NONE" if predicted_value in [None, "NONE"]
                else str(predicted_value).strip().upper()
            )
        else:
            expected_normalized = str(expected_value or "").strip().lower()
            predicted_normalized = str(predicted_value or "").strip().lower()

        row[f"expected_{field}"] = expected_value
        row[f"predicted_{field}"] = predicted_value

        row[f"{field}_correct"] = (
            expected_normalized == predicted_normalized
        )

    row["all_correct"] = all(
        row[f"{field}_correct"] for field in FIELDS
    )

    row["error"] = ""

    results.append(row)

    status = "PASS" if row["all_correct"] else "MISMATCH"

    print(
        f"[{index}/{len(records)}] "
        f"{record['id']}: {status}"
    )

    # Small delay between requests
    time.sleep(2)


# Save detailed results
if results:

    fieldnames = list(dict.fromkeys(
        key for row in results for key in row.keys()
    ))

    with open(
        OUTPUT_PATH,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

    # Calculate metrics using successful API responses only
    successful = [
        row for row in results
        if not row.get("error")
    ]

    failed = len(results) - len(successful)

    print("\n===== VALIDATION RESULTS =====")

    for field in FIELDS:

        correct = sum(
            row.get(f"{field}_correct", False)
            for row in successful
        )

        total = len(successful)

        accuracy = (
            correct / total * 100
            if total else 0
        )

        print(
            f"{field}: {correct}/{total} "
            f"({accuracy:.2f}%)"
        )

    exact = sum(
        row.get("all_correct", False)
        for row in successful
    )

    total = len(successful)

    exact_accuracy = (
        exact / total * 100
        if total else 0
    )

    print(
        f"\nExact match: {exact}/{total} "
        f"({exact_accuracy:.2f}%)"
    )

    print(f"API errors: {failed}")
    print(f"Successfully evaluated: {len(successful)}/{len(records)}")
    print(f"\nDetailed results saved to: {OUTPUT_PATH}")

else:
    print("No validation records found.")
