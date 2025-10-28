import csv
import sys
from pathlib import Path

def main():
    if len(sys.argv) < 2:
        print("Usage: python prune_csv.py <csv_file>")
        sys.exit(1)

    csv_file = Path(sys.argv[1])

    if not csv_file.exists():
        print(f"Error: file '{csv_file}' not found.")
        sys.exit(1)

    keyword = input("Enter keyword to prune: ").strip().lower()
    pruned_file = Path("pruned.csv")

    kept_rows = []
    pruned_rows = []

    with csv_file.open(newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if keyword in row["title"].lower():
                pruned_rows.append(row)
            else:
                kept_rows.append(row)

    # Write pruned entries
    if pruned_rows:
        with pruned_file.open("a", newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=["title", "publication_date"])
            if pruned_file.stat().st_size == 0:  # Write header only if file is empty
                writer.writeheader()
            writer.writerows(pruned_rows)

    # Overwrite the original CSV with kept rows
    with csv_file.open("w", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["title", "publication_date"])
        writer.writeheader()
        writer.writerows(kept_rows)

    print(f"Moved {len(pruned_rows)} matching entries to '{pruned_file}'")
    print(f"{len(kept_rows)} entries remain in '{csv_file}'")

if __name__ == "__main__":
    main()
