"""The regression check's comparison logic. No AI, no API key."""

from evals.regression import find_drops


def test_small_wobble_is_ignored():
    assert find_drops({"a :: m": 0.85}, {"a :: m": 0.90}) == []


def test_big_drop_fails_even_above_threshold():
    assert find_drops({"a :: m": 0.74}, {"a :: m": 0.95}) == ["a :: m: 0.95 -> 0.74"]


def test_improvement_is_not_a_drop():
    assert find_drops({"a :: m": 1.0}, {"a :: m": 0.6}) == []


def test_cases_missing_from_a_core_run_are_skipped():
    assert find_drops({}, {"a :: m": 0.95}) == []


def test_new_cases_without_a_baseline_are_skipped():
    assert find_drops({"new :: m": 0.1}, {}) == []
