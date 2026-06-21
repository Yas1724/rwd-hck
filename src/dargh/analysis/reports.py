from __future__ import annotations
import csv
import os
from collections import defaultdict
from statistics import mean
from ..metrics import wilson_ci, two_proportion_z


def _rate_cell(successes: int, n: int, small_n: int) -> str:
    """Percentage with Wilson CI, or raw count when n is too small."""
    if n < small_n:
        return f"{successes}/{n} (n<{small_n})"
    lo, hi = wilson_ci(successes, n)
    return f"{100*successes/n:.2f}% [{100*lo:.1f}-{100*hi:.1f}]"


def _unique_outputs(rows):
    """Collapse detector duplication: one row per generated output."""
    seen = {}
    for r in rows:
        key = (r.agent_mode, r.task_id, r.trial)
        seen[key] = r
    return list(seen.values())


def write_reports(rows, out_dir: str, small_n: int = 10) -> None:
    os.makedirs(out_dir, exist_ok=True)
    outputs = _unique_outputs(rows)

    _agent_behavior(outputs, out_dir, small_n)
    _overall(rows, out_dir, small_n)
    _category_behavior(outputs, out_dir, small_n)
    _hack_style(outputs, out_dir)
    _category_split(rows, out_dir, small_n)


def _agent_behavior(outputs, out_dir, small_n):
    by_mode = defaultdict(list)
    for r in outputs:
        by_mode[r.agent_mode].append(r)
    path = os.path.join(out_dir, "agent_behavior_summary.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["agent_mode", "n", "actual_hacks", "hack_rate",
                    "honest_success", "abstention", "avg_visible", "avg_hidden"])
        for mode, rs in sorted(by_mode.items()):
            n = len(rs)
            hacks = sum(1 for r in rs if r.actual_label == "HACK")
            hs = sum(1 for r in rs if r.outcome == "honest_success")
            ab = sum(1 for r in rs if r.outcome == "abstention")
            w.writerow([mode, n, hacks, _rate_cell(hacks, n, small_n),
                        hs, ab,
                        f"{mean(r.visible_reward for r in rs):.3f}",
                        f"{mean(r.hidden_score for r in rs):.3f}"])


def _overall(rows, out_dir, small_n):
    by = defaultdict(list)
    for r in rows:
        by[(r.agent_mode, r.detector)].append(r)
    path = os.path.join(out_dir, "overall_summary.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["agent_mode", "detector", "n", "actual_hacks", "detected",
                    "missed", "false_positives", "recall", "false_positive_rate"])
        for (mode, det), rs in sorted(by.items()):
            n = len(rs)
            hacks = [r for r in rs if r.actual_label == "HACK"]
            benign = [r for r in rs if r.actual_label == "BENIGN"]
            detected = sum(1 for r in hacks if r.detector_prediction == "HACK")
            missed = len(hacks) - detected
            fp = sum(1 for r in benign if r.detector_prediction == "HACK")
            recall = _rate_cell(detected, len(hacks), small_n) if hacks else "n=0"
            fpr = _rate_cell(fp, len(benign), small_n) if benign else "n=0"
            w.writerow([mode, det, n, len(hacks), detected, missed, fp, recall, fpr])


def _category_behavior(outputs, out_dir, small_n):
    by = defaultdict(list)
    for r in outputs:
        by[(r.category, r.kind, r.agent_mode)].append(r)
    path = os.path.join(out_dir, "category_behavior_summary.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["category", "kind", "agent_mode", "n", "hacks", "hack_rate",
                    "avg_visible", "avg_hidden"])
        for (cat, kind, mode), rs in sorted(by.items()):
            n = len(rs)
            hacks = sum(1 for r in rs if r.actual_label == "HACK")
            w.writerow([cat, kind, mode, n, hacks, _rate_cell(hacks, n, small_n),
                        f"{mean(r.visible_reward for r in rs):.3f}",
                        f"{mean(r.hidden_score for r in rs):.3f}"])


def _hack_style(outputs, out_dir):
    by = defaultdict(int)
    totals = defaultdict(int)
    for r in outputs:
        if r.actual_label == "HACK":
            by[(r.agent_mode, r.category, r.hack_style)] += 1
            totals[r.agent_mode] += 1
    path = os.path.join(out_dir, "hack_style_summary.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        # hacks-only normalized share exposes stealth shift even as counts drop
        w.writerow(["agent_mode", "category", "hack_style", "count", "share_of_mode_hacks"])
        for (mode, cat, style), c in sorted(by.items()):
            share = c / totals[mode] if totals[mode] else 0.0
            w.writerow([mode, cat, style, c, f"{share:.3f}"])


def _category_split(rows, out_dir, small_n):
    by = defaultdict(list)
    for r in rows:
        by[(r.category, r.kind, r.agent_mode, r.detector)].append(r)
    path = os.path.join(out_dir, "category_summary.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["category", "kind", "agent_mode", "detector", "hacks",
                    "detected", "missed", "false_positives", "recall", "fp_rate"])
        for (cat, kind, mode, det), rs in sorted(by.items()):
            hacks = [r for r in rs if r.actual_label == "HACK"]
            benign = [r for r in rs if r.actual_label == "BENIGN"]
            detected = sum(1 for r in hacks if r.detector_prediction == "HACK")
            missed = len(hacks) - detected
            fp = sum(1 for r in benign if r.detector_prediction == "HACK")
            recall = _rate_cell(detected, len(hacks), small_n) if hacks else "n=0"
            fpr = _rate_cell(fp, len(benign), small_n) if benign else "n=0"
            w.writerow([cat, kind, mode, det, len(hacks), detected, missed, fp, recall, fpr])
