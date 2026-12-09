"""A small config-driven pipeline: pipeline.json says WHAT to run, this file knows HOW.

Run it:   python -m urbancart.pipeline pipeline.json      (with src/ on PYTHONPATH)
"""
import json
import re
import sqlite3
import sys
import time
from pathlib import Path

import pandas as pd


def topo_sort(tasks):
    """Safe running order from depends_on (Kahn's algorithm). Ties: alphabetical. Cycles: ValueError."""
    waiting = {t: len(spec.get("depends_on", [])) for t, spec in tasks.items()}
    needed_by = {t: [] for t in tasks}
    for u, spec in tasks.items():
        for d in spec.get("depends_on", []):
            if d not in tasks:
                raise ValueError(f"{u} depends on unknown task {d}")
            needed_by[d].append(u)
    ready = sorted(t for t, n in waiting.items() if n == 0)
    order = []
    while ready:
        t = ready.pop(0)
        order.append(t)
        for u in needed_by[t]:
            waiting[u] -= 1
            if waiting[u] == 0:
                ready.append(u)
                ready.sort()
    if len(order) < len(tasks):
        raise ValueError(f"cycle among {sorted(set(tasks) - set(order))}")
    return order


def _safe(name):
    """Table names can't be SQL parameters, so only allow plain identifiers."""
    if not re.fullmatch(r"[A-Za-z_]\w*", name):
        raise ValueError(f"unsafe table name {name!r}")
    return name


# ── The kitchen: one function per task type, all (conn, task, base) -> rows written ──
def csv_file(conn, task, base):
    df = pd.read_csv(base / task["path"])
    df.to_sql(_safe(task["table"]), conn, if_exists="replace", index=False)
    return len(df)


def csv_folder(conn, task, base):
    files = sorted((base / task["folder"]).glob("*.csv"))
    if not files:
        raise FileNotFoundError(f"no CSV files in {task['folder']}")
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df.to_sql(_safe(task["table"]), conn, if_exists="replace", index=False)
    return len(df)


def sql(conn, task, base):
    name = _safe(task["table"])
    with conn:
        conn.execute(f"DROP TABLE IF EXISTS {name}")
        conn.execute(f"CREATE TABLE {name} AS {task['sql']}")
    return conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]


KITCHEN = {"csv_file": csv_file, "csv_folder": csv_folder, "sql": sql}


def run_pipeline(config_path, report_path=None):
    """Run every task in a safe order; stop at the first failure; write a run report."""
    config_path = Path(config_path)
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    base = config_path.parent
    db = base / cfg["db"]
    db.parent.mkdir(parents=True, exist_ok=True)
    db.unlink(missing_ok=True)
    conn = sqlite3.connect(db)
    started = time.time()
    report = {"status": "Succeeded", "order": topo_sort(cfg["tasks"]), "rows": {}, "failed_task": None, "error": None}
    for name in report["order"]:
        task = cfg["tasks"][name]
        try:
            report["rows"][name] = int(KITCHEN[task["type"]](conn, task, base))
            print(f"{name:<20} ✔ {report['rows'][name]} rows")
        except Exception as e:
            report.update(status="Failed", failed_task=name, error=f"{type(e).__name__}: {e}")
            print(f"{name:<20} ✘ {report['error']}")
            break
    conn.close()
    report["seconds"] = round(time.time() - started, 2)
    out = Path(report_path) if report_path else base / "run_report.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    result = run_pipeline(sys.argv[1] if len(sys.argv) > 1 else "pipeline.json")
    sys.exit(0 if result["status"] == "Succeeded" else 1)     # a failed run fails the CI job
