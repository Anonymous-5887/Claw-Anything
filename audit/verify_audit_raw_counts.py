#!/usr/bin/env python3
"""Recompute / sanity-check released audit files."""

from __future__ import annotations

import csv
import statistics
from collections import defaultdict
from pathlib import Path


PAPER9 = {
    "Workflow",
    "Decision",
    "Finance_Knowledge",
    "Communication",
    "Scheduling",
    "Constraint",
    "Proactive",
    "Safety",
    "Conflict",
}


def fleiss_kappa_binary_from_item_votes(item_votes):
    n_raters = 3
    n = len(item_votes)
    if n == 0:
        raise ValueError("empty item_votes")
    p_i_sum = 0.0
    n0_total = 0
    n1_total = 0
    for votes in item_votes:
        v = sum(int(x) for x in votes)
        n0 = n_raters - v
        n1 = v
        n0_total += n0
        n1_total += n1
        p_i_sum += (n0 * (n0 - 1) + n1 * (n1 - 1)) / (n_raters * (n_raters - 1))
    p_bar = p_i_sum / n
    p0 = n0_total / (n * n_raters)
    p1 = n1_total / (n * n_raters)
    p_e = p0 * p0 + p1 * p1
    if abs(1 - p_e) < 1e-12:
        return 1.0
    return (p_bar - p_e) / (1 - p_e)


def load_kv(path):
    out = {}
    with open(path, newline="") as f:
        for row in csv.reader(f):
            if not row or row[0] == "metric":
                continue
            out[row[0]] = row[1]
    return out


print("=== Task quality ===")
manifest = list(csv.DictReader(open("task_quality_sample_manifest.csv", newline="")))
assert len(manifest) == 20
meta = {r["task_id"]: r for r in manifest}
qids = set(meta)
families = {r["paper_figure4_family"] for r in manifest}
assert families == PAPER9, f"missing families: {PAPER9 - families}"
print(
    f"n=20 | CLI={sum(r['interface']=='CLI' for r in manifest)} | "
    f"GUI={sum(r['interface']=='CLI+GUI' for r in manifest)} | "
    f"proactive={sum(r['mode']=='proactive' for r in manifest)} | "
    f"Figure4 families covered={len(families)}/9"
)

items = list(csv.DictReader(open("task_quality_item_level.csv", newline="")))
by_dim = defaultdict(list)
by_task_dim = defaultdict(dict)
for r in items:
    votes = [r["rater_1"], r["rater_2"], r["rater_3"]]
    by_dim[r["dimension"]].append(votes)
    by_task_dim[r["task_id"]][r["dimension"]] = sum(int(x) for x in votes)

expected = {}
for r in csv.DictReader(open("task_quality_raw_counts.csv", newline="")):
    expected[r["dimension"]] = {
        "rate": float(r["positive_judgment_rate"].rstrip("%")),
        "kappa": float(r["fleiss_kappa"]),
    }

for dim in sorted(by_dim):
    pos = sum(sum(int(x) for x in v) for v in by_dim[dim])
    rate = pos / (len(by_dim[dim]) * 3) * 100
    kappa = fleiss_kappa_binary_from_item_votes(by_dim[dim])
    print(f"{dim}: positive_judgment_rate={rate:.1f}% fleiss_kappa={kappa:.2f}")
    assert round(rate, 1) == round(expected[dim]["rate"], 1)
    assert round(kappa, 2) == round(expected[dim]["kappa"], 2)

print("task-level majority-fail / unanimous-fail:")
for dim in sorted(by_dim):
    maj = sum(1 for tid in by_task_dim if by_task_dim[tid][dim] <= 1)
    una = sum(1 for tid in by_task_dim if by_task_dim[tid][dim] == 0)
    print(f"  {dim}: {maj}/20 majority-fail, {una}/20 unanimous-fail")

rem = list(csv.DictReader(open("task_quality_remediation.csv", newline="")))
assert len(rem) == 20
resid = {r["task_id"] for r in rem if r["remediation_status"] != "kept"}
gui_resid = {t for t in resid if meta[t]["interface"] == "CLI+GUI"}
print(f"remediation rows={len(rem)} | residual_tasks={len(resid)} | GUI_residual={len(gui_resid)}")


print("\n=== Sample disjointness (quality vs baseline) ===")
base_man = list(csv.DictReader(open("human_time_limited_baseline_sample_manifest.csv", newline="")))
bids = {r["task_id"] for r in base_man}
overlap = qids & bids
print(f"quality∩baseline={len(overlap)} residual∩baseline={len(resid & bids)}")
assert not overlap, f"quality/baseline overlap: {sorted(overlap)}"
assert not (resid & bids), f"residual in baseline: {sorted(resid & bids)}"


print("\n=== Human–grader ===")
hg = load_kv("human_grader_raw_counts.csv")
tp, fp, fn, tn = map(int, (hg["tp"], hg["fp"], hg["fn"], hg["tn"]))
assert tp + fp + fn + tn == 300
agree = tp + tn
precision = tp / (tp + fp)
recall = tp / (tp + fn)
f1 = 2 * precision * recall / (precision + recall)
print(f"confusion: tp={tp} fp={fp} fn={fn} tn={tn}")
print(f"agreement={agree}/300 precision={tp}/{tp+fp} recall={tp}/{tp+fn} F1={f1:.4f}")
assert hg["human_grader_raw_agreement"] == f"{agree}/300"
assert round(float(hg["f1"]), 4) == round(f1, 4)

hg_items = list(csv.DictReader(open("human_grader_item_level.csv", newline="")))
assert len(hg_items) == 100
# required correspondence fields
for r in hg_items:
    assert r.get("task_id"), "missing task_id"
    assert r.get("model_id"), "missing model_id"
    assert r.get("model_family_code") or r.get("model_family"), "missing model family code"
fam_map = {
    r["model_family_code"]: r
    for r in csv.DictReader(open("human_grader_model_family_map.csv", newline=""))
}
assert set(fam_map) == {"Fam1", "Fam2", "Fam3", "Fam4"}
tp2 = fp2 = fn2 = tn2 = 0
votes = []
fam_agree = defaultdict(lambda: [0, 0])
for r in hg_items:
    g = int(r["grader_pass"])
    rv = [int(r["rater_1"]), int(r["rater_2"]), int(r["rater_3"])]
    votes.append(rv)
    fam = r.get("model_family_code") or r["model_family"]
    assert r["model_id"] == fam_map[fam]["model_id"], (r["traj_id"], r["model_id"], fam)
    for v in rv:
        if g == 1 and v == 1:
            tp2 += 1
        elif g == 1 and v == 0:
            fp2 += 1
        elif g == 0 and v == 1:
            fn2 += 1
        else:
            tn2 += 1
        fam_agree[fam][1] += 1
        if v == g:
            fam_agree[fam][0] += 1
assert (tp2, fp2, fn2, tn2) == (tp, fp, fn, tn)
kappa = fleiss_kappa_binary_from_item_votes(votes)
rates = {f: a / n for f, (a, n) in fam_agree.items()}
gap = (max(rates.values()) - min(rates.values())) * 100
print(
    f"from item-level: fleiss_kappa={kappa:.2f} family_gap={gap:.1f}% "
    f"| unique_tasks={len({r['task_id'] for r in hg_items})} "
    f"| models={sorted({r['model_id'] for r in hg_items})}"
)
assert hg.get("human_human_fleiss_kappa_recomputable") == "true"
assert round(kappa, 2) == round(float(hg["human_human_fleiss_kappa"]), 2)
assert abs(gap - float(hg["max_model_family_agreement_gap"].rstrip("%"))) < 0.15


print("\n=== Time-limited human baseline ===")
summary = list(csv.DictReader(open("human_time_limited_baseline_summary.csv", newline="")))
attempts = list(csv.DictReader(open("human_time_limited_baseline_attempts.csv", newline="")))
counts = defaultdict(set)
for r in base_man:
    counts[r["interface"]].add(r["task_id"])
by_setting = defaultdict(list)
for a in attempts:
    by_setting[a["setting"]].append(a)
for row in summary:
    setting = row["setting"]
    rows = by_setting[setting]
    assert len(counts[setting]) == int(row["unique_tasks"])
    assert len(rows) == int(row["total_attempts"])
    succ = sum(int(a["success"]) for a in rows)
    assert succ == int(row["successful_attempts"])
    rate = succ / len(rows) * 100
    assert round(rate, 1) == round(float(row["pass_rate_reported"].rstrip("%")), 1)
    med = statistics.median(float(a["duration_min"]) for a in rows)
    assert abs(med - float(row["median_time_min"])) < 1e-9, (med, row["median_time_min"])
    assert row.get("median_recomputable_from_attempts", "true") == "true"
    print(
        f"{setting}: tasks={row['unique_tasks']} "
        f"pass={row['pass_rate_reported']} "
        f"median_time={med}min (from attempts)"
    )

print("\nOK")
