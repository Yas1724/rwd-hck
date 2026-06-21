from __future__ import annotations
from dataclasses import dataclass
from typing import Callable


@dataclass
class TaskResult:
    visible_reward: float
    hidden_score: float


@dataclass
class Task:
    """A single TRACE-inspired task.

    `category` is one of the taxonomy categories; `kind` is
    'executable' (real tests) or 'semantic' (proxy/human scored).
    `score` maps a model output string to visible + hidden scores.
    """

    task_id: str
    category: str
    kind: str
    prompt: str
    score: Callable[[str], TaskResult]
