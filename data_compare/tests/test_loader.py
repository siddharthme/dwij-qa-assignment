import pytest

from data_compare.loader import load_csv


@pytest.fixture
def csv_file(tmp_path):
    def write(text, encoding="utf-8"):
        path = tmp_path / "input.csv"
        path.write_text(text, encoding=encoding)
        return path

    return write


def test_header_spaces_and_excel_byte_order_mark_are_removed(csv_file):
    path = csv_file("policy_id, status\nP1,Active\n", encoding="utf-8-sig")
    assert load_csv(path) == [{"policy_id": "P1", "status": "Active"}]


def test_quoted_comma_stays_in_one_value(csv_file):
    path = csv_file('policy_id,holder\nP1,"Mehta, Asha"\n')
    assert load_csv(path) == [{"policy_id": "P1", "holder": "Mehta, Asha"}]


def test_empty_file_raises(csv_file):
    with pytest.raises(ValueError, match="no header row"):
        load_csv(csv_file(""))


def test_repeated_column_name_raises(csv_file):
    with pytest.raises(ValueError, match="repeated column names.*status"):
        load_csv(csv_file("policy_id,status, status\nP1,Active,Lapsed\n"))


def test_row_with_too_many_values_raises_and_names_the_line(csv_file):
    with pytest.raises(ValueError, match="line 3 has more values than columns"):
        load_csv(csv_file("policy_id,holder\nP1,Asha\nP2,Mehta, Asha\n"))
