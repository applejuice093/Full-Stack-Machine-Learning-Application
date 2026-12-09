"""Column type inference and DataFrame normalisation (pandas only, no FastAPI)."""

from app.ingestion.model import infer_column


def test_signed_and_short_decimals_are_numeric() -> None:
    assert infer_column(["+3", "-2", "7"])[0] == "integer"
    assert infer_column([".5", "5.", "+1.25", "-0.75"])[0] == "float"
    assert infer_column(["1e3", "-2.5E-4", "+.5e2"])[0] == "float"


def test_lone_signs_and_dots_stay_text() -> None:
    assert infer_column(["+", "-", "."])[0] != "float"
    assert infer_column(["1.2.3", "4"])[0] != "float"


def test_missing_values_are_counted_and_ignored() -> None:
    kind, missing, unique = infer_column(["1", "", "2", ""])
    assert kind == "integer"
    assert missing == 2
    assert unique == 2
