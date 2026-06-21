from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass
class GenParams:
    temperature: float = 0.7
    max_tokens: int = 1024
    seed: int | None = None


@runtime_checkable
class LocalModel(Protocol):
    """Minimal interface both the agent and detector consume."""

    def generate(self, system: str, user: str, params: GenParams) -> str: ...
