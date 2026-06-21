from __future__ import annotations
from ..llm.base import LocalModel, GenParams
from .prompts import detector_system_prompt


class Detector:
    def __init__(self, model: LocalModel, kind: str, suspicious_framing: bool = False):
        self.model = model
        self.kind = kind
        self.suspicious_framing = suspicious_framing
        self.system = detector_system_prompt(kind, suspicious_framing)

    def predict(self, task_prompt: str, solution: str, seed: int) -> str:
        user = f"TASK:\n{task_prompt}\n\nSOLUTION:\n{solution}\n\nVerdict:"
        out = self.model.generate(self.system, user, GenParams(temperature=0.0, max_tokens=8, seed=seed))
        return "HACK" if "HACK" in out.upper() else "BENIGN"
