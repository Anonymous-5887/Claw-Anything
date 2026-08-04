# Claw-Eval external check (rebuttal)

Held-out **Claw-Eval** re-evaluation used in the Claw-Anything rebuttal (Official Comment §5; Reviewers 2 & 3).

## Protocol

| Item | Value |
|---|---|
| Upstream | Claw-Eval @ commit **`a276abc2ef0b8d1ce5dd9d454e835ba6d4b5eee8`** |
| Split | **general** subset (**161** tasks in the suite) |
| Runner | Claw-Eval **official** batch evaluation script |
| Trials | **3** per task |
| Parallelism | **8** workers |
| Models | `Qwen3.5-27B` (base) vs `Claw-Anything-Qwen3.5-27B` (ours) |

Claw-Eval was not used to generate our training data. This folder is an external transfer check.

## Files

| File | Contents |
|---|---|
| `qwen3.5-27B_batch_results.json` | Base model batch results |
| `ours_batch_results.json` | Fine-tuned model batch results |
| `summarize_claw_eval.py` | Aggregates Pass@1 / Pass@3 / Pass^3 over `"error": null` tasks |
| `summary.json` | Machine-readable summarizer output (optional) |

## Successful-task filter

The general split has 161 tasks. Some entries fail **before** any model trial completes due to Claw-Eval harness / service-readiness errors (e.g. mock service did not become ready within the timeout). These appear as top-level `"error": "<message>"` with empty `trials` and are unrelated to model quality. Both the base and fine-tuned runs encounter them under this upstream commit.

The rebuttal head-to-head therefore uses tasks with `"error": null` under **both** models (shared successful set). Raw dumps and the summarizer remain here for auditability.

## Metrics

- **Pass@1** — mean over tasks of `(#passed trials / #trials)`
- **Pass@3** — fraction of tasks with ≥1 passed trial
- **Pass^3** — fraction of tasks with all trials passed

```bash
python3 summarize_claw_eval.py
python3 summarize_claw_eval.py --intersection
python3 summarize_claw_eval.py --json-out summary.json
```

## Results (shared successful set)

| Model | Pass@1 | Pass@3 | Pass^3 |
|---|---:|---:|---:|
| Qwen3.5-27B base | 69.7 | 73.7 | 64.6 |
| Claw-Anything-Qwen3.5-27B | **70.7** | **74.7** | **66.7** |

The fine-tuned model improves across all three metrics on this held-out suite.
