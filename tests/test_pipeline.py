import json
import sqlite3
from pathlib import Path

import pytest
from urbancart.pipeline import run_pipeline, topo_sort

REPO = Path(__file__).resolve().parents[1]


def test_order_respects_dependencies():
    cfg = json.loads((REPO / "pipeline.json").read_text(encoding="utf-8"))
    order = topo_sort(cfg["tasks"])
    for name, spec in cfg["tasks"].items():
        for dep in spec["depends_on"]:
            assert order.index(dep) < order.index(name), f"{dep} must run before {name}"


def test_cycle_is_refused():
    with pytest.raises(ValueError):
        topo_sort({"a": {"depends_on": ["b"]}, "b": {"depends_on": ["a"]}})


def test_pipeline_runs_end_to_end(tmp_path):
    report = run_pipeline(REPO / "pipeline.json", report_path=tmp_path / "report.json")
    assert report["status"] == "Succeeded"
    assert report["rows"]["load_orders"] == 60
    conn = sqlite3.connect(REPO / "output" / "urbancart.db")
    total = conn.execute("SELECT SUM(Revenue) FROM daily_store_sales").fetchone()[0]
    by_cat = conn.execute("SELECT SUM(Revenue) FROM category_sales").fetchone()[0]
    conn.close()
    assert total == by_cat, "every order must land in exactly one category (no join duplicates)"
