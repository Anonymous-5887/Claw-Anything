#!/usr/bin/env python3
"""Summarize Claw-Eval batch_results.json: Pass@1 / Pass@3 / Pass^3.

Only tasks with ``"error": null`` and a non-empty ``trials`` list are counted.
Metric definitions match claw-anything batch aggregation:

  Pass@1  = mean over tasks of (#passed trials / #trials)
  Pass@3  = fraction of tasks with at least one passed trial  (k=3)
  Pass^3  = fraction of tasks where all trials passed         (k=3)

Usage:
  python summarize_claw_eval.py
  python summarize_claw_eval.py --files ours_batch_results.json qwen3.5-27B_batch_results.json
  python summarize_claw_eval.py --intersection
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def load_results(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(f"{path}: expected a JSON list of task results")
    return data


def is_normal(task: dict[str, Any]) -> bool:
    """Evaluation succeeded: top-level error is null and trials exist."""
    if task.get("error") is not None:
        return False
    trials = task.get("trials") or []
    return len(trials) > 0


def task_pass_rate(task: dict[str, Any]) -> float:
    trials = task["trials"]
    return sum(1 for tr in trials if tr.get("passed")) / len(trials)


def summarize(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(tasks)
    if n == 0:
        return {
            "n_tasks": 0,
            "pass_at_1": 0.0,
            "pass_at_3": 0.0,
            "pass_hat_3": 0.0,
            "n_pass_at_1_trials": 0,
            "n_trials": 0,
            "n_pass_at_3": 0,
            "n_pass_hat_3": 0,
        }

    pass_rates = [task_pass_rate(t) for t in tasks]
    n_any = sum(1 for t in tasks if any(tr.get("passed") for tr in t["trials"]))
    n_all = sum(1 for t in tasks if all(tr.get("passed") for tr in t["trials"]))
    n_trial_pass = sum(1 for t in tasks for tr in t["trials"] if tr.get("passed"))
    n_trials = sum(len(t["trials"]) for t in tasks)

    return {
        "n_tasks": n,
        "pass_at_1": sum(pass_rates) / n,
        "pass_at_3": n_any / n,
        "pass_hat_3": n_all / n,
        "n_pass_at_1_trials": n_trial_pass,
        "n_trials": n_trials,
        "n_pass_at_3": n_any,
        "n_pass_hat_3": n_all,
    }


def fmt_pct(x: float) -> str:
    return f"{100.0 * x:.1f}"


def print_report(label: str, total: int, n_err: int, stats: dict[str, Any]) -> None:
    print(f"\n=== {label} ===")
    print(f"  total tasks in file : {total}")
    print(f"  errored / skipped   : {n_err}")
    print(f"  normal (error=null) : {stats['n_tasks']}")
    if stats["n_tasks"] == 0:
        print("  (no normal tasks)")
        return
    print(
        f"  Pass@1  : {fmt_pct(stats['pass_at_1'])}%  "
        f"({stats['n_pass_at_1_trials']}/{stats['n_trials']} trials)"
    )
    print(
        f"  Pass@3  : {fmt_pct(stats['pass_at_3'])}%  "
        f"({stats['n_pass_at_3']}/{stats['n_tasks']} tasks, ≥1 pass)"
    )
    print(
        f"  Pass^3  : {fmt_pct(stats['pass_hat_3'])}%  "
        f"({stats['n_pass_hat_3']}/{stats['n_tasks']} tasks, all pass)"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--dir",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Directory containing batch_results JSON files",
    )
    parser.add_argument(
        "--files",
        nargs="+",
        default=["qwen3.5-27B_batch_results.json", "ours_batch_results.json"],
        help="Result JSON filenames (relative to --dir, or absolute)",
    )
    parser.add_argument(
        "--intersection",
        action="store_true",
        help="Also report metrics on the intersection of normal task_ids across all files",
    )
    parser.add_argument(
        "--json-out",
        type=Path,
        default=None,
        help="Optional path to write machine-readable summary JSON",
    )
    args = parser.parse_args()

    loaded: list[tuple[str, list[dict[str, Any]], list[dict[str, Any]]]] = []
    out: dict[str, Any] = {}

    for name in args.files:
        path = Path(name)
        if not path.is_absolute():
            path = args.dir / path
        data = load_results(path)
        normal = [t for t in data if is_normal(t)]
        errored = [t for t in data if not is_normal(t)]
        stats = summarize(normal)
        label = path.name
        print_report(label, len(data), len(errored), stats)
        loaded.append((label, data, normal))
        out[label] = {
            "path": str(path),
            "total": len(data),
            "errored": len(errored),
            **stats,
            "pass_at_1_pct": round(100.0 * stats["pass_at_1"], 1),
            "pass_at_3_pct": round(100.0 * stats["pass_at_3"], 1),
            "pass_hat_3_pct": round(100.0 * stats["pass_hat_3"], 1),
        }

    if args.intersection and len(loaded) >= 2:
        id_sets = [{t["task_id"] for t in normal} for _, _, normal in loaded]
        common = set.intersection(*id_sets)
        print(f"\n=== Intersection ({len(common)} shared normal task_ids) ===")
        out["intersection"] = {"n_tasks": len(common), "models": {}}
        for label, _, normal in loaded:
            subset = [t for t in normal if t["task_id"] in common]
            stats = summarize(subset)
            print_report(f"{label} ∩", len(subset), 0, stats)
            out["intersection"]["models"][label] = {
                **stats,
                "pass_at_1_pct": round(100.0 * stats["pass_at_1"], 1),
                "pass_at_3_pct": round(100.0 * stats["pass_at_3"], 1),
                "pass_hat_3_pct": round(100.0 * stats["pass_hat_3"], 1),
            }

    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"\nWrote {args.json_out}")


if __name__ == "__main__":
    main()
