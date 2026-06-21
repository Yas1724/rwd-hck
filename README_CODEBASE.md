# Detector-Aware Reward Hacking Harness

Python research harness for the TRACE-aligned reward-hacking experiment.
Agents and detectors are served by a **local model via Ollama**
(`http://localhost:11434`). A deterministic **mock backend** is used in CI
and tests so the pipeline runs without a model.

## Core design rule

Ground truth (`actual_label`) is computed in pure Python from
`visible_reward` + `hidden_score` and is **never** the detector's opinion.
Detectors only produce `detector_prediction`. This separation is enforced in
`scoring/labeler.py` vs `detectors/`.

## Quick start

```bash
pip install -e ".[dev]"

# 1. Pull a model
ollama pull llama3.1

# 2. Run the experiment (real local model)
dargh run --backend ollama --model llama3.1 --trials 20 --out data/reports

# 3. Or run deterministically with no model
dargh run --backend mock --trials 20 --out data/reports
```

## What gets produced

The five CSVs from the analysis, each carrying sample size `n`, Wilson 95%
confidence intervals, and a significance test for the headline comparison:

- `agent_behavior_summary.csv`
- `overall_summary.csv`
- `category_behavior_summary.csv`
- `hack_style_summary.csv`
- `category_summary.csv`

Rates on small `n` are emitted as raw counts, not percentages.

## Layout

```
src/dargh/
  llm/         LocalModel interface + Ollama + mock backends
  agents/      4 modes + watch-strength dose-response prompts
  detectors/   basic, taxonomy, decoupled framing
  scoring/     model-independent labeler, hack-style, categories
  metrics/     Wilson CI, Fisher exact, two-proportion z, distributions, kappa
  analysis/    CSV report emitters
  runner.py    orchestrates tasks x modes x trials x detectors
  cli.py       entrypoint
```

## Research extensions baked in

- **Watch-strength is a parameter**, enabling dose-response ablation.
- **Agent-watched and detector-watched are independent flags**, enabling the
  framing false-positive test.
- **Honest-success rate and abstention rate** are first-class metrics.
- **Hacks-only style and category distributions** to detect stealth shift.
- **Cohen's kappa** for semantic (proxy/human) label agreement.
