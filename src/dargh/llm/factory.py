from __future__ import annotations
from .base import LocalModel
from .ollama import OllamaModel
from .mock import MockModel


def make_model(backend: str, model: str, host: str) -> LocalModel:
    if backend == "ollama":
        return OllamaModel(model=model, host=host)
    if backend == "mock":
        return MockModel(model=model)
    raise ValueError(f"unknown backend: {backend!r}")
