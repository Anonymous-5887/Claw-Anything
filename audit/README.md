# Audit Annotation Sheets and Summary Statistics

This directory contains the annotation sheets, sampling manifests, summary tables, and recomputation scripts that support the human-expert audit results reported in the Claw-Anything rebuttal (Official Comment §4).

Related external transfer check (Claw-Eval): see `../claw-eval-res/README.md` (not part of this audit folder).

---

## 1. Three Audit Protocols

| # | Study | What it answers |
|---|---|---|
| 1 | **Task-quality audit** | Do construction-verified 200-set tasks look reasonable to external experts? |
| 2 | **Human–grader agreement** | Do automatic graders align with humans on model trajectories from the 200-set? |
| 3 | **Time-limited human baseline** | How do humans perform under the same tools and a hard time limit? |

Quality-audit and baseline task sets are **disjoint** (`quality∩baseline=0`).

---

## 2. Stratified Sampling

| Study | Sample |
|---|---|
| Task quality | n=20; CLI=15, CLI+GUI=5, proactive=3; 9/9 Figure 4 families |
| Human–grader | n=100 trajectories (100 distinct 200-set `task_id`s); CLI=75, CLI+GUI=25; proactive=5; 4 models × 25; covers all 9 Figure 4 families |
| Time-limited baseline | CLI=30, CLI+GUI=10; no overlap with the quality sample |

---

## 3. Task Quality (Selected-Set Review)

Targets: tasks already admitted to the **200-set** (construction-time reference execution + human review). Three external experts rated 20 tasks independently.

| Dimension | Affirmative rate (/60) | Fleiss' κ | Unanimous | 2–1 |
|---|---:|---:|---:|---:|
| need_reasonableness | 91.7% (55/60) | 0.56 | 18/20 | 2/20 |
| persona_consistency | 91.7% (55/60) | 0.56 | 18/20 | 2/20 |
| evidence_sufficiency | 90.0% (54/60) | 0.44 | 17/20 | 3/20 |
| solvability | 93.3% (56/60) | 0.73 | 19/20 | 1/20 |
| grader_correctness | 93.3% (56/60) | 0.73 | 19/20 | 1/20 |

| Criterion | Result |
|---|---:|
| `remediation_status=kept` | **20/20** |
| Residual / unfit | **0/20** |

Item-level notes: `task_quality_item_level.csv`, `task_quality_remediation.csv`. Rubric: `task_quality_rubric.md`.

---

## 4. Human–Grader Agreement

**269/300** vote-level agreement · F1=0.8324 · human–human Fleiss' κ=0.61 · max model-family agreement gap=8.0%.

Because every task in the 200-set passed construction-time human verification, this study measures grader–human alignment on a **human-validated benchmark**. All **100** trajectories map to **100 distinct** 200-set `task_id`s (verified against `benchmark/`).

| Field | Meaning |
|---|---|
| `traj_id` | Audit row id (`H001`…) |
| `task_id` | Benchmark task in the 200-set |
| `model_id` / `model_display` | Evaluated model |
| `model_family_code` | `Fam1`–`Fam4` (used for the reported family-gap) |
| `interface` / `paper_figure4_family` / `mode` | Stratification metadata |
| `grader_pass` | Automatic grader pass/fail |
| `rater_1..3` | Blind human votes (annotators did not see auto scores or model identity at labeling time) |

Family ↔ model mapping: `human_grader_model_family_map.csv`

| Code | Model |
|---|---|
| Fam1 | Claude Sonnet 4.5 |
| Fam2 | GPT-5.5 |
| Fam3 | Claude Opus 4.7 |
| Fam4 | Qwen3.6-27B |

### Trajectory payloads are not shipped

Full agent traces for these 100 runs exceed **10 GB** and are omitted from the anonymous release. This folder ships **trajectory IDs** (`traj_id`) plus the correspondence table above (`task_id`, model, grader/human votes). Reviewers can map each row to the corresponding 200-set task directory under `benchmark/`; raw trace JSONL is available from the authors upon request after deanonymization if needed.

---

## 5. Time-Limited Human Baseline

Same tools as the agent; **15 min/task**; no reference. Protocol: `human_baseline_protocol.md`.

| Setting | Pass@1 | Median time |
|---|---:|---:|
| CLI | 10.0% (9/90) | 12.0 min |
| CLI+GUI | 23.3% (7/30) | 10.1 min |

Construction-time human verification (executability + grader alignment) and this timed blind baseline are complementary protocols.

---

## 6. File Inventory

| File | Role |
|---|---|
| `task_quality_sample_manifest.csv` | Quality-sample task list |
| `task_quality_item_level.csv` / `task_quality_raw_counts.csv` / `task_quality_remediation.csv` | Quality votes & remediation |
| `task_quality_rubric.md` | Quality rubric |
| `human_grader_item_level.csv` | 100 traj ↔ task ↔ model ↔ votes |
| `human_grader_model_family_map.csv` | Fam1–Fam4 → model names |
| `human_grader_raw_counts.csv` | Confusion / agreement summary |
| `human_time_limited_baseline_sample_manifest.csv` | Baseline task list |
| `human_time_limited_baseline_attempts.csv` / `…_summary.csv` | Baseline attempts |
| `human_baseline_protocol.md` | Baseline protocol |
| `category_mapping_figure4.csv` | Category ↔ Figure 4 family |
| `verify_audit_raw_counts.py` | Recompute & assert reported numbers |

---

## 7. Recomputation

```bash
cd audit
python3 verify_audit_raw_counts.py
```

Expected terminal summary includes: quality rates, `quality∩baseline=0`, human–grader `269/300` / F1 / κ / family gap, and baseline Pass@1 / median times.
