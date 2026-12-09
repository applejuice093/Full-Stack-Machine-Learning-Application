"""Keep the Python model registry in sync with the shared/frontend catalogues."""

import json
import re
from pathlib import Path

import pytest

from app.training.pipeline import build_pipeline
from app.training.registry import (
    CLASSIFICATION,
    REGRESSION,
    default_search,
    estimator,
    model_task,
    search_space,
)

REPO = Path(__file__).resolve().parents[2]
ALL_MODELS = sorted(CLASSIFICATION | REGRESSION)


def test_task_sets_do_not_overlap() -> None:
    assert not CLASSIFICATION & REGRESSION


def test_shared_algorithms_json_matches_registry() -> None:
    shared = json.loads((REPO / "shared/constants/algorithms.json").read_text())
    assert set(shared["classification"]) == CLASSIFICATION
    assert set(shared["regression"]) == REGRESSION


def test_frontend_model_list_matches_registry() -> None:
    source = (REPO / "frontend/src/lib/models.ts").read_text()
    pairs = re.findall(r'id: "([a-z_]+)",\s*name: "[^"]+",\s*task: "(classification|regression)"', source)
    assert pairs, "could not read models from models.ts"
    assert {model: task for model, task in pairs} == {model: model_task(model) for model in ALL_MODELS}


def test_unknown_model_raises_key_error() -> None:
    with pytest.raises(KeyError):
        model_task("not_a_model")


@pytest.mark.parametrize("model_id", ALL_MODELS)
def test_search_space_keys_fit_the_pipeline(model_id: str) -> None:
    pipeline = build_pipeline(model_id, estimator(model_id), ["x"], ["c"])
    for feature_count in (2, 10):
        space = search_space(model_id, feature_count)
        assert space, model_id
        for key, values in space.items():
            assert values, key
            pipeline.set_params(**{key: values[0]})
    assert default_search(model_id) in {"grid", "random"}
