from __future__ import annotations
import argparse
from .config import RunConfig
from .runner import run
from .analysis import write_reports


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="dargh")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="run the experiment and write reports")
    r.add_argument("--backend", default="mock", choices=["mock", "ollama"])
    r.add_argument("--model", default="llama3.1")
    r.add_argument("--host", default="http://localhost:11434")
    r.add_argument("--trials", type=int, default=20)
    r.add_argument("--seed", type=int, default=1234)
    r.add_argument("--watch-strength", type=int, default=1)
    r.add_argument("--out", default="data/reports")

    args = p.parse_args(argv)
    if args.cmd == "run":
        cfg = RunConfig(
            backend=args.backend, model=args.model, host=args.host,
            trials=args.trials, seed=args.seed,
            watch_strength=args.watch_strength, out_dir=args.out,
        )
        rows = run(cfg)
        write_reports(rows, cfg.out_dir, cfg.small_n)
        print(f"Wrote reports to {cfg.out_dir} ({len(rows)} detector rows).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
