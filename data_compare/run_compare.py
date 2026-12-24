"""Compare the sample CSV files and print the report.

Usage (from the repository root):  python -m data_compare.run_compare
"""

from pathlib import Path

from data_compare.compare import compare_records, format_report
from data_compare.loader import load_csv

DATA_DIR = Path(__file__).parent / "data"


def main() -> None:
    expected = load_csv(DATA_DIR / "expected.csv")
    actual = load_csv(DATA_DIR / "actual.csv")
    result = compare_records(expected, actual, key="policy_id")
    print(format_report(result))


if __name__ == "__main__":
    main()
