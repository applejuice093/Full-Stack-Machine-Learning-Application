"""Text-format parsing edge cases that only need pandas/numpy/PyYAML."""

import pytest

from app.ingestion.errors import ParseError
from app.ingestion.parse import parse_bytes


def test_jsonl_reports_invalid_json_separately_from_non_objects() -> None:
    with pytest.raises(ParseError, match="Line 2 is not valid JSON"):
        parse_bytes(b'{"a": 1}\n{"a": \n', "rows.jsonl")
    with pytest.raises(ParseError, match="Line 2 is not a JSON object"):
        parse_bytes(b'{"a": 1}\n[1, 2]\n', "rows.jsonl")


def test_csv_rows_with_extra_values_are_rejected() -> None:
    with pytest.raises(ParseError, match="Row 3 has 3 values but the header has 2 columns"):
        parse_bytes(b"a,b\n1,2\n3,4,5\n", "wide.csv")


def test_csv_trailing_empty_cells_and_short_rows_are_accepted() -> None:
    dataset = parse_bytes(b"a,b\n1,2,\n3\n", "loose.csv")
    assert dataset.rows == [["1", "2"], ["3", ""]]
    assert dataset.missing_values == 1
