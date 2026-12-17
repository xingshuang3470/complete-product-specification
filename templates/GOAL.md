---
document_id: GOAL-<PRODUCT>
product: <产品名称>
authority: Frozen
status: Confirmed
version: 0.1.0
---

# 目标与红线（Frozen）

> 本文件只能由人类仲裁者修改。执行 Agent 只能提交 `proposals/PROP-xxx.md` 提案，不得直接编辑。

## 产品目标

#### GOAL-001｜目标标题
- Status: Confirmed
- Authority-Level: Frozen
- Statement: 一句话可验证的目标陈述。
- Metric: 可测量的成功信号（指标、目标值、测量方式）。
- Invalidation-Condition: Never

## 范围边界（Non-Goals）

- 明确不做：……（理由：……）

## 红线约束（NEVER）

| 编号 | 约束 | 检测方式 |
|---|---|---|
| NEVER-001 | 不得…… | 脚本/检查/评审项 |

## 权威顺序

```text
用户明确确认 > GOAL.md 与 spec/ 契约层 > 来源材料（SRC） > 代码现状 > 历史文档
```

## 状态枚举

`Proposed` / `Draft` / `Planned` / `Open` / `In-Progress` / `Confirmed` / `Delivered` / `Approved` / `Resolved` / `Closed` / `Deprecated`

## 默认裁决

- 冲突未决时：按较严阈值执行 / 暂停相关功能并记录 OPEN。
- 未实装能力：必须返回明确的“未支持”语义，不得静默成功。
