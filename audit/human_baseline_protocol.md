# Protocol: Time-limited Human Baseline

本协议对应 rebuttal 中的 **time-limited human baseline**，**不是** human/expert ceiling。

## 1. 目标

在与 agent **相同的任务环境与工具可见性**下，估计人类在有限时间内的成功率和耗时，作为对照基线。

## 2. 样本

- CLI：30 个任务
- CLI+GUI：10 个任务
- 抽样清单：`human_time_limited_baseline_sample_manifest.csv`
- 分层轴：interface、reactive/proactive、Figure 4 类别族（受真实分布约束）
- **与任务质量审计样本完全不重叠**，以避免先评 `grader_correctness` 再盲做同一题的污染

## 3. 专家

- 3 位外部专家（`E1`–`E3`）
- 不在作者名单中，未参与 benchmark 构造或模型训练
- 每位专家对清单中全部任务各做一次尝试（CLI 30 + GUI 10）

## 4. 时间与失败规则

- CLI 统一时限：**15 分钟 / 题**
- CLI+GUI 统一时限：**15 分钟 / 题**
- **超时记失败**
- 允许中途放弃，记失败；耗时记录到放弃/超时时刻

## 5. 允许与不允许

允许：

- 使用与 agent 相同的工具/服务接口与只读环境信息
- 查阅公开工具文档（非本题 reference solution）

不允许：

- 查看 reference solution / grader 源码 / 官方答案
- 预先对评测题做专项训练或试跑
- 专家之间讨论本题

## 6. 记录与公开粒度

公开：

- 任务抽样清单
- **attempt 级**记录：`human_time_limited_baseline_attempts.csv`（`setting, task_id, expert_id, success, duration_min`）
- 按 setting 汇总：`human_time_limited_baseline_summary.csv`

因此成功率与 **中位耗时均可从 attempts 复算**。

## 7. 如何解读结果

| 设置 | Pass@1 | 中位耗时 |
|---|---:|---:|
| CLI | 10.0% (`9/90`) | 12.0 min（attempts 可复算） |
| CLI+GUI | 23.3% (`7/30`) | 10.1 min（attempts 可复算） |

- CLI 人类 10% 低于部分模型：主要反映 **长上下文检索 + 限时**，不是人类能力上限。
- 人类 GUI > CLI、模型常相反：人类短时 GUI 操作相对直接；模型更擅长长日志 CLI 检索，GUI grounding 更弱。

## 8. 与“human-verified 200-set”的关系（易混点）

| | 构造期审核 | 本 baseline |
|---|---|---|
| 目的 | 任务可执行、grader 对齐、环境可跑通 | 限时盲做成功率对照 |
| 是否可看 reference / grader 规格 | **可以**（审核需要） | **不可以** |
| 时限 | 无 15 分钟硬限 | **15 分钟硬限**，超时失败 |
| 能否用 10% CLI 否定 human-verified | **不能** | 本实验不衡量构造审核通过率 |

“human-verified”指构造流水线中的 reference-execution + 人工审核；本表 10% / 23.3% 只描述限时 baseline。
