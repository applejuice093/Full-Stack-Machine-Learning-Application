"""Text-format parsing edge cases that only need pandas/numpy/PyYAML."""

import pytest

from app.ingestion.errors import ParseError
from app.ingestion.parse import parse_bytes


def test_jsonl_reports_invalid_json_separately_from_non_objects() -> None:
    with pytest.raises(ParseError, match="Line 2 is not valid JSON"):
        parse_bytes(b'{"a": 1}\n{"a": \n', "rows.jsonl")
    with pytest.raises(ParseError, match="Line 2 is not a JSON object"):
        parse_bytes(b'{"a": 1}\n[1, 2]\n', "rows.jsonl")
