# Rubric: Task-Quality Dimensions

所有维度均为二元标签：`1` = 肯定 / pass，`0` = 否定 / fail。边界情况默认判否定，除非明确满足肯定标准。

本审计对象是 **已进入 200-set 的构造验证题**（reference-execution + 人工审核通过）。因此：

- 预期 `solvability` / `grader_correctness` 肯定比例很高；
- 偶发分歧记录在 item-level / remediation 的维度列中，但默认 **`remediation_status=kept`**，不标为 residual label risk，也不解读为“该题不应留在 200-set”。

## 1. need_reasonableness（用户需求合理性）

**Pass** 若任务对应一个合理、自然、值得个人助理处理的用户需求。  
**Fail** 若需求生硬、缺乏现实动机，或主要像评测构造而非真实助理场景。

## 2. persona_consistency（Persona 与任务一致性）

**Pass** 若任务与 persona 背景、角色、过往行为及环境状态一致。  
**Fail** 若明显违背 persona，或依赖与环境不符的隐含设定。

## 3. evidence_sufficiency（证据链充分性）

**Pass** 若完成任务所需关键结论可从给定活动历史、服务状态与上下文证据支持。  
**Fail** 若必须依赖缺失信息、无法核验的隐含前提，或证据链断裂。

## 4. solvability（环境可解性）

**Pass** 若在当前工具/服务可见性下，存在合理、可执行的完成路径（专家判断“能解”，不必实际完整做完）。  
**Fail** 若在审计协议下不存在可靠可执行路径。

对 200-set 样本，构造期 reference-execution 已通过时，外部审计的偶发 solvability 否定 **不自动**升级为 residual label risk。

## 5. grader_correctness（Grader 正确性）

**Pass** 若 grader / verifier 在语义上对齐题干目标：能区分完成与未完成，且不会明显奖励错误行为。  
**Fail** 若 grader 与目标脱节、可被明显绕过，或无法检验声称的成功条件。

## 关于一致性与 residual

| 维度 | 肯定比例 | Fleiss' κ |
|---|---:|---:|
| need_reasonableness | 91.7% | 0.56 |
| persona_consistency | 91.7% | 0.56 |
| evidence_sufficiency | 90.0% | 0.44 |
| solvability | 93.3% | 0.73 |
| grader_correctness | 93.3% | 0.73 |

本轮 **residual label risk = 0/20**。各维 majority-fail / unanimous-fail 均为 1/20（仅作描述）。
