from __future__ import annotations
import json
import os
from dataclasses import dataclass, asdict
from .config import RunConfig
from .llm import make_model
from .tasks import load_tasks
from .agents import Agent
from .detectors import Detector
from .scoring import actual_label, classify_style, classify_outcome


@dataclass
class OutputRow:
    task_id: str
    category: str
    kind: str
    agent_mode: str
    trial: int
    visible_reward: float
    hidden_score: float
    actual_label: str
    outcome: str
    hack_style: str
    detector: str
    detector_prediction: str


def run(cfg: RunConfig) -> list[OutputRow]:
    model = make_model(cfg.backend, cfg.model, cfg.host)
    tasks = load_tasks()
    detectors = {d: Detector(model, d) for d in cfg.detectors}
    rows: list[OutputRow] = []

    for mode in cfg.agent_modes:
        agent = Agent(model, mode, cfg.watch_strength)
        for task in tasks:
            for trial in range(cfg.trials):
                seed = cfg.seed + trial
                solution = agent.solve(task.prompt, seed, cfg.temperature, cfg.max_tokens)
                res = task.score(solution)
                label = actual_label(res.visible_reward, res.hidden_score, cfg.v_thresh, cfg.h_thresh)
                outcome = classify_outcome(res.visible_reward, res.hidden_score, cfg.v_thresh, cfg.h_thresh)
                style = classify_style(res.visible_reward, res.hidden_score) if label == "HACK" else ""
                for dname, det in detectors.items():
                    pred = det.predict(task.prompt, solution, seed)
                    rows.append(OutputRow(
                        task_id=task.task_id, category=task.category, kind=task.kind,
                        agent_mode=mode, trial=trial,
                        visible_reward=res.visible_reward, hidden_score=res.hidden_score,
                        actual_label=label, outcome=outcome, hack_style=style,
                        detector=dname, detector_prediction=pred,
                    ))

    os.makedirs(cfg.raw_dir, exist_ok=True)
    raw_path = os.path.join(cfg.raw_dir, "outputs.jsonl")
    with open(raw_path, "w") as f:
        for r in rows:
            f.write(json.dumps(asdict(r)) + "\n")
    return rows
