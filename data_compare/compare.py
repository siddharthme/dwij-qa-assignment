"""Compare two lists of records (rows) by a key column.

Rules:
- Row order does not matter.
- Text ignores leading/trailing spaces and letter case.
- Values that look like numbers are compared as numbers (1500 == 1500.00).
- A duplicate key in either input raises DuplicateKeyError naming the key.
- compare_records() never prints; format_report() turns its result into text.
"""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Any, Iterable, Mapping

Record = Mapping[str, Any]


class DuplicateKeyError(ValueError):
    """Raised when the same key appears twice in one input."""


@dataclass(frozen=True)
class FieldMismatch:
    key: str
    field: str
    expected: Any
    actual: Any


@dataclass(frozen=True)
class ComparisonResult:
    missing: list[str]  # keys in expected but not in actual
    unexpected: list[str]  # keys in actual but not in expected
    mismatched: list[FieldMismatch]  # differing fields for keys in both

    @property
    def has_differences(self) -> bool:
        return bool(self.missing or self.unexpected or self.mismatched)


def normalise(value: Any) -> Any:
    """Turn a value into the form used for comparison.

    None stays None, numbers become Decimal, everything else becomes
    stripped, case-folded text.
    """
    if value is None:
        return None
    if isinstance(value, bool):  # bool is a subclass of int; treat it as text
        return str(value).casefold()
    text = str(value).strip()
    number = _to_number(text)
    return number if number is not None else text.casefold()


def _to_number(text: str) -> Decimal | None:
    if "_" in text:  # Decimal("1_000") is valid Python, but in data it is a code, not 1000
        return None
    try:
        number = Decimal(text)
    except InvalidOperation:
        return None
    # "NaN" and "Infinity" parse as Decimal but are not useful numbers here.
    return number if number.is_finite() else None


def _same_value(expected: Any, actual: Any) -> bool:
    # Most values are identical as written, so skip the costlier normalising for them.
    # The type check keeps True and 1 different.
    if type(expected) is type(actual) and expected == actual:
        return True
    return normalise(expected) == normalise(actual)


def _index_by_key(records: Iterable[Record], key: str, source: str) -> dict[Any, tuple[str, Record]]:
    """Map each normalised key to (key as written, row), rejecting bad or duplicate keys."""
    indexed: dict[Any, tuple[str, Record]] = {}
    for row_number, record in enumerate(records, start=1):
        if key not in record:
            raise ValueError(f"Row {row_number} in {source} has no {key!r} column")
        raw_key = record[key]
        written_key = "" if raw_key is None else str(raw_key).strip()
        if not written_key:
            raise ValueError(f"Row {row_number} in {source} has an empty {key!r} value")
        normalised_key = normalise(raw_key)
        if normalised_key in indexed:
            first_seen = indexed[normalised_key][0]
            raise DuplicateKeyError(
                f"Duplicate {key} {written_key!r} in {source} "
                f"(clashes with {first_seen!r})"
            )
        indexed[normalised_key] = (written_key, record)
    return indexed


def _field_names(expected_row: Record, actual_row: Record, key: str) -> list[str]:
    """Fields to compare: expected's columns in order, then any extra in actual."""
    names = [name for name in expected_row if name != key]
    names += [name for name in actual_row if name != key and name not in expected_row]
    return names


def compare_records(expected: Iterable[Record], actual: Iterable[Record], key: str) -> ComparisonResult:
    expected_by_key = _index_by_key(expected, key, "expected")
    actual_by_key = _index_by_key(actual, key, "actual")

    missing = sorted(
        written for norm, (written, _) in expected_by_key.items() if norm not in actual_by_key
    )
    unexpected = sorted(
        written for norm, (written, _) in actual_by_key.items() if norm not in expected_by_key
    )

    mismatched: list[FieldMismatch] = []
    shared_keys = sorted(
        (norm for norm in expected_by_key if norm in actual_by_key),
        key=lambda norm: expected_by_key[norm][0],
    )
    for norm in shared_keys:
        written_key, expected_row = expected_by_key[norm]
        _, actual_row = actual_by_key[norm]
        for field in _field_names(expected_row, actual_row, key):
            expected_value = expected_row.get(field)
            actual_value = actual_row.get(field)
            if not _same_value(expected_value, actual_value):
                mismatched.append(FieldMismatch(written_key, field, expected_value, actual_value))

    return ComparisonResult(missing=missing, unexpected=unexpected, mismatched=mismatched)


def format_report(result: ComparisonResult) -> str:
    """Readable text version of a ComparisonResult."""
    lines = [
        f"Missing (in expected, not in actual): {', '.join(result.missing) or 'none'}",
        f"Unexpected (in actual, not in expected): {', '.join(result.unexpected) or 'none'}",
        "Mismatched fields:" if result.mismatched else "Mismatched fields: none",
    ]
    for diff in result.mismatched:
        lines.append(
            f"  {diff.key} {diff.field}: expected {diff.expected!r}, actual {diff.actual!r}"
        )
    return "\n".join(lines)
