from pathlib import Path

import pytest

from data_compare.compare import (
    DuplicateKeyError,
    FieldMismatch,
    compare_records,
    format_report,
)
from data_compare.loader import load_csv

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def row(policy_id, holder="Asha Mehta", premium="1500.00", status="Active"):
    return {"policy_id": policy_id, "holder": holder, "premium": premium, "status": status}


def test_sample_csv_files_give_the_documented_result():
    result = compare_records(
        load_csv(DATA_DIR / "expected.csv"), load_csv(DATA_DIR / "actual.csv"), key="policy_id"
    )

    assert result.missing == ["P1004"]
    assert result.unexpected == ["P1006"]
    assert result.mismatched == [
        FieldMismatch("P1003", "premium", "980.00", "890.00"),
        FieldMismatch("P1005", "status", "Active", "Cancelled"),
    ]


def test_identical_records_have_no_differences():
    rows = [row("P1"), row("P2")]
    result = compare_records(rows, [dict(r) for r in rows], key="policy_id")
    assert not result.has_differences


def test_row_order_does_not_matter():
    expected = [row("P1"), row("P2"), row("P3")]
    result = compare_records(expected, list(reversed(expected)), key="policy_id")
    assert not result.has_differences


def test_text_ignores_outer_spaces_and_case():
    expected = [row("P1", holder="Ravi Kumar", status="Active")]
    actual = [row("P1", holder="  ravi KUMAR ", status="ACTIVE")]
    assert not compare_records(expected, actual, key="policy_id").has_differences


def test_inner_text_differences_still_count():
    expected = [row("P1", holder="Ravi Kumar")]
    actual = [row("P1", holder="Ravi  Kumar")]  # two spaces inside
    result = compare_records(expected, actual, key="policy_id")
    assert result.mismatched == [FieldMismatch("P1", "holder", "Ravi Kumar", "Ravi  Kumar")]


@pytest.mark.parametrize(
    "expected_premium, actual_premium",
    [("1500", "1500.00"), ("2200.50", "2200.5"), (" 980.0 ", "980"), (1500, "1500.00"), (19.99, "19.990")],
)
def test_numbers_compare_by_value(expected_premium, actual_premium):
    result = compare_records(
        [row("P1", premium=expected_premium)], [row("P1", premium=actual_premium)], key="policy_id"
    )
    assert not result.has_differences


def test_different_numbers_are_reported():
    result = compare_records(
        [row("P1", premium="980.00")], [row("P1", premium="890.00")], key="policy_id"
    )
    assert result.mismatched == [FieldMismatch("P1", "premium", "980.00", "890.00")]


def test_number_and_text_are_different():
    result = compare_records(
        [row("P1", premium="1500")], [row("P1", premium="fifteen hundred")], key="policy_id"
    )
    assert len(result.mismatched) == 1


def test_underscored_code_is_not_a_number():
    result = compare_records(
        [row("P1", holder="1_000")], [row("P1", holder="1000")], key="policy_id"
    )
    assert result.mismatched == [FieldMismatch("P1", "holder", "1_000", "1000")]


def test_true_and_one_are_different():
    result = compare_records([row("P1", status=True)], [row("P1", status=1)], key="policy_id")
    assert result.mismatched == [FieldMismatch("P1", "status", True, 1)]


def test_keys_match_regardless_of_spaces_and_case():
    result = compare_records([row("P1001")], [row(" p1001 ")], key="policy_id")
    assert not result.has_differences


@pytest.mark.parametrize("side", ["expected", "actual"])
def test_duplicate_key_raises_and_names_the_key(side):
    good = [row("P1"), row("P2")]
    duplicated = [row("P1"), row("P2"), row("P2", holder="Someone Else")]
    expected, actual = (duplicated, good) if side == "expected" else (good, duplicated)

    with pytest.raises(DuplicateKeyError, match=rf"Duplicate policy_id 'P2' in {side}"):
        compare_records(expected, actual, key="policy_id")


def test_keys_that_differ_only_in_case_are_duplicates():
    with pytest.raises(DuplicateKeyError, match="P1"):
        compare_records([row("P1"), row("p1 ")], [], key="policy_id")


def test_row_without_key_column_raises():
    with pytest.raises(ValueError, match="Row 2 in actual has no 'policy_id' column"):
        compare_records([row("P1")], [row("P1"), {"holder": "No Key"}], key="policy_id")


def test_empty_key_value_raises():
    with pytest.raises(ValueError, match="empty 'policy_id'"):
        compare_records([row("  ")], [], key="policy_id")


def test_field_present_on_one_side_only_is_a_mismatch():
    expected = [{"policy_id": "P1", "status": "Active"}]
    actual = [{"policy_id": "P1", "status": "Active", "agent": "A7"}]
    result = compare_records(expected, actual, key="policy_id")
    assert result.mismatched == [FieldMismatch("P1", "agent", None, "A7")]


def test_empty_inputs():
    assert not compare_records([], [], key="policy_id").has_differences
    result = compare_records([row("P1")], [], key="policy_id")
    assert result.missing == ["P1"]


def test_compare_records_does_not_print(capsys):
    compare_records([row("P1")], [row("P2")], key="policy_id")
    assert capsys.readouterr().out == ""


def test_format_report_lists_every_difference():
    result = compare_records(
        [row("P1", premium="10"), row("P2")], [row("P1", premium="11"), row("P3")], key="policy_id"
    )
    report = format_report(result)
    assert "Missing (in expected, not in actual): P2" in report
    assert "Unexpected (in actual, not in expected): P3" in report
    assert "P1 premium: expected '10', actual '11'" in report


def test_format_report_when_nothing_differs():
    report = format_report(compare_records([row("P1")], [row("P1")], key="policy_id"))
    assert report.count("none") == 3
