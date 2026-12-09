"""Feature role detection and pipeline assembly (pandas + scikit-learn only)."""

import numpy as np
import pandas as pd

from app.training.pipeline import build_pipeline, column_roles
from app.training.registry import estimator


def test_numeric_column_with_gaps_stays_numeric() -> None:
    frame = pd.DataFrame({"x": [1.0, np.nan, 3.0], "y": ["a", None, "b"]})
    assert column_roles(frame, ["x", "y"]) == (["x"], ["y"])


def test_stringified_nan_is_treated_as_missing() -> None:
    frame = pd.DataFrame({"x": [1.0, np.nan, 3.0]}).astype(str)
    assert column_roles(frame, ["x"]) == (["x"], [])


def test_naive_bayes_pipeline_skips_scaling() -> None:
    pipeline = build_pipeline("naive_bayes", estimator("naive_bayes"), ["x"], [])
    numeric = pipeline.named_steps["preprocess"].transformers[0][1]
    assert "scaler" not in numeric.named_steps


def test_polynomial_regression_wraps_estimator() -> None:
    pipeline = build_pipeline("polynomial_regression", estimator("polynomial_regression"), ["x"], [])
    model = pipeline.named_steps["model"]
    assert list(model.named_steps) == ["poly", "reg"]
