import csv
from pathlib import Path


def load_csv(path: str | Path) -> list[dict[str, str]]:
    """Read a CSV file with a header row into a list of dicts (one per row).

    Raises ValueError for a repeated column name or a row with more values than
    columns; otherwise data would be lost or compared under the wrong column.
    """
    path = Path(path)
    # utf-8-sig also handles files saved by Excel with a byte-order mark.
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"{path} has no header row")
        names = [name.strip() for name in reader.fieldnames]
        repeated = sorted({name for name in names if names.count(name) > 1})
        if repeated:
            raise ValueError(f"{path} has repeated column names: {repeated}")
        reader.fieldnames = names

        rows = []
        for row in reader:
            if None in row:  # DictReader stores surplus values under None
                raise ValueError(
                    f"{path} line {reader.line_num} has more values than columns "
                    "(is a comma missing its quotes?)"
                )
            rows.append(row)
        return rows
