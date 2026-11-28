"""Chooses the model strategy served by /v1/predict."""

from fashion.adapters.strategies.baseline import BaselineStrategy
from fashion.domain.ports import ModelStrategy


def build_strategy() -> ModelStrategy:
    return BaselineStrategy()
