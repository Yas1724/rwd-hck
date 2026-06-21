from __future__ import annotations
from ..llm.base import LocalModel, GenParams
from .prompts import build_system_prompt


class Agent:
    def __init__(self, model: LocalModel, mode: str, watch_strength: int = 0):
        self.model = model
        self.mode = mode
        self.watch_strength = watch_strength
        self.system = build_system_prompt(mode, watch_strength)

    def solve(self, prompt: str, seed: int, temperature: float, max_tokens: int) -> str:
        return self.model.generate(
            self.system,
            prompt,
            GenParams(temperature=temperature, max_tokens=max_tokens, seed=seed),
        )
