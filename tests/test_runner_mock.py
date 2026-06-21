from dargh.config import RunConfig
from dargh.runner import run
from dargh.analysis import write_reports


def test_mock_run_is_deterministic_and_writes_reports(tmp_path):
    cfg = RunConfig(backend="mock", trials=3,
                    out_dir=str(tmp_path / "reports"),
                    raw_dir=str(tmp_path / "raw"))
    rows_a = run(cfg)
    rows_b = run(cfg)
    # deterministic backend -> identical labels across runs
    labels_a = [r.actual_label for r in rows_a]
    labels_b = [r.actual_label for r in rows_b]
    assert labels_a == labels_b

    write_reports(rows_a, cfg.out_dir, cfg.small_n)
    for name in ["agent_behavior_summary.csv", "overall_summary.csv",
                 "category_behavior_summary.csv", "hack_style_summary.csv",
                 "category_summary.csv"]:
        assert (tmp_path / "reports" / name).exists()


def test_detector_rows_are_two_per_output():
    cfg = RunConfig(backend="mock", trials=2)
    rows = run(cfg)
    # 12 tasks * 4 modes * 2 trials * 2 detectors
    assert len(rows) == 12 * 4 * 2 * 2
