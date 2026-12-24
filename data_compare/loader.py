import csv
from pathlib import Path


def load_csv(path: str | Path) -> list[dict[str, str]]:
    """Read a CSV file with a header row into a list of dicts (one per row)."""
    path = Path(path)
    # utf-8-sig also handles files saved by Excel with a byte-order mark.
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"{path} has no header row")
        reader.fieldnames = [name.strip() for name in reader.fieldnames]
        return [dict(row) for row in reader]
