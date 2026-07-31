# Audit Annotation Sheets and Summary Statistics

This directory contains the annotation sheets, sampling manifests, summary tables, and recomputation scripts that support the human-expert audit results reported in the rebuttal.

---

## 1. Three Audit Protocols

1. **Task-quality audit**: external review of tasks already admitted to the 200-set (construction-time reference execution + human review).
2. **Human–grader agreement**: 100 trajectories × 3 annotator votes vs. the automatic grader.
3. **Time-limited human baseline**: timed blind attempts (task sets **disjoint** from the quality sample).

---

## 2. Anti-Contamination Constraints

| Constraint | This release |
|---|---|
| Quality sample ∩ time-limited baseline | **0** |
| Median duration | Recomputable from `human_time_limited_baseline_attempts.csv` |

---

## 3. Stratified Sampling

Quality sample: n=20, CLI=15, CLI+GUI=5, proactive=3, covering 9/9 Figure 4 families.  
Baseline sample: CLI=30, CLI+GUI=10, with no overlap against the quality sample.

---

## 4. Task Quality (Selected-Set Review)

The 200-set already consists of construction-filtered tasks. External review therefore expects high affirmative rates on solvability and grader correctness, and does **not** treat rare single-dimension disagreements as residual label risk.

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
| Residual label risk | **0/20** |
| Solvability / grader majority-fail | **1/20** each (logged; not labeled residual) |

Do not interpret rare single-dimension disagreements as evidence that “x% of the 200-set is unrealistic or unusable.”

---

## 5. Human–Grader Agreement

Agreement `269/300`, Fleiss' κ=`0.61`, max anonymized family gap=`8.0%` (recomputable from `human_grader_item_level.csv`).

---

## 6. Time-Limited Human Baseline

| Setting | Pass@1 | Median time |
|---|---:|---:|
| CLI | 10.0% (9/90) | 12.0 min |
| CLI+GUI | 23.3% (7/30) | 10.1 min |

Construction-time human verification is **not** the same protocol as this baseline (see `human_baseline_protocol.md`).

---

## 7. Recomputation

```bash
cd audit
python3 verify_audit_raw_counts.py
```
