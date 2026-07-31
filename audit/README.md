# Audit Annotation Sheets and Summary Statistics

本目录汇总了用于计算 rebuttal 中三位人工专家审计结果的标注表、抽样清单、汇总统计与复算脚本。

对应 rebuttal：`claw-anything/rebuttal/reviewer1_rebuttal_zh.md`、`reviewer3_rebuttal_zh.md`、`metareview_rebuttal_zh.md`。

---

## 1. 覆盖的三类审计

1. **任务质量审计**：对已进入 200-set（构造期 reference-execution + 人工审核）的样本做外部复核  
2. **Human–grader agreement**：100 条轨迹 × 3 人票 vs grader  
3. **Time-limited human baseline**：限时盲做基线（与质量样本 **任务集合不重叠**）

---

## 2. 关键防污染约束

| 约束 | 本版本 |
|---|---|
| 质量样本 ∩ 限时基线 | **0** |
| 中位耗时 | 可由 `human_time_limited_baseline_attempts.csv` 复算 |

---

## 3. 分层抽样

质量样本：n=20，CLI=15，CLI+GUI=5，proactive=3，覆盖 Figure 4 的 9/9 大类。  
基线样本：CLI=30，CLI+GUI=10，与质量样本无交集。

---

## 4. 任务质量（优集复核口径）

200-set 入库题已是筛选后的优集；外部审计预期 **可解性 / grader 很高**，且 **不把偶发分歧标成 residual label risk**。

| 指标 | 标注者肯定比例 | Fleiss' κ | 全票 | 2–1 |
|---|---:|---:|---:|---:|
| need_reasonableness | 91.7%（55/60） | 0.56 | 18/20 | 2/20 |
| persona_consistency | 91.7%（55/60） | 0.56 | 18/20 | 2/20 |
| evidence_sufficiency | 90.0%（54/60） | 0.44 | 17/20 | 3/20 |
| solvability | 93.3%（56/60） | 0.73 | 19/20 | 1/20 |
| grader_correctness | 93.3%（56/60） | 0.73 | 19/20 | 1/20 |

| 口径 | 结果 |
|---|---:|
| `remediation_status=kept` | **20/20** |
| residual label risk | **0/20** |
| solvability / grader majority-fail | 各 **1/20**（记录在案，不标 residual） |

不要把单维偶发分歧写成“200 题中有 x% 不真实/不可用”。

---

## 5. Human–grader

agreement `269/300`，κ=`0.61`，family-gap=`8.0%`（`human_grader_item_level.csv` 可复算）。

---

## 6. Time-limited human baseline

| 设置 | Pass@1 | 中位耗时 |
|---|---:|---:|
| CLI | 10.0%（9/90） | 12.0 min |
| CLI+GUI | 23.3%（7/30） | 10.1 min |

构造期 human-verified ≠ 本 baseline（见 `human_baseline_protocol.md`）。

---

## 7. 复算

```bash
cd claw-anything_rebuttal/audit
python3 verify_audit_raw_counts.py
```
