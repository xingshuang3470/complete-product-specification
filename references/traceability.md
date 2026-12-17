# 需求标注与追溯规范

## ID 与条目类型

| 前缀 | 含义 | 核心要求 |
|---|---|---|
| `DOC-001` | 一份来源材料 | 版本、日期、所有者、定位方式 |
| `SRC-001` | 最小有效原文片段 | 文档、精确位置、短摘录 |
| `REQ-F-001` | 功能需求 | 理由、状态、原始来源 |
| `REQ-NF-001` | 非功能需求 | 指标、边界、验证方法、来源 |
| `IMPL-001` | 技术实现条目 | 实现需求、方法、理由、备选、来源 |
| `AC-001` | 验收条目 | 验证需求、测试步骤、来源 |
| `DEC-001` | 已确认决策 | 决策、理由、确认来源 |
| `ASM-001` | 假设 | 假设内容、影响、验证方式 |
| `INF-001` | 归纳或推断 | AI 补全标记、依据、提议状态 |
| `REC-001` | 设计建议 | AI 补全标记、理由、提议状态 |
| `RISK-001` | 风险 | 影响、可能性、缓解、验证 |
| `CFL-001` | 冲突 | 冲突双方、类型、严重度、解决状态 |
| `OPEN-001` | 待确认项 | 问题、阻塞范围、负责人 |
| `RM-001` | 路线阶段 | 需求范围、依赖、准入和退出条件 |
| `CHG-001` | 变更记录 | 旧版本、新版本、原因、批准和影响 |
| `GOAL-001` | 产品目标 | 目标陈述、成功信号、所属目标层（冻结） |

编号一经使用不得回收。废弃条目保留原 ID，使用 `Status: Deprecated` 和 `Supersedes` 关系指向替代者。

状态取值必须来自封闭枚举（`Proposed` / `Draft` / `Planned` / `Open` / `In-Progress` / `Confirmed` / `Delivered` / `Approved` / `Resolved` / `Closed` / `Deprecated`），语义与不变式见 `references/governance.md` §5。未确认的需求不得配有已确认的验收。

## 正文简洁标注

将机器可读字段放在每个条目的开头，正文保持自然可读：

```text
#### REQ-F-001｜条目标题
- Status: Confirmed
- Rationale: 为什么需要该功能。
- Statement: 必须实现的可验证需求。
- Trace: SRC-001,SRC-002; DEC-001
```

条目正文随后描述流程和约束。`Trace` 使用分号分组，同类 ID 使用英文逗号分隔。无原始依据的 AI 补全使用：

```text
- Origin: AI-supplement
- Status: Proposed
- Trace: NONE
```

`NONE` 只允许用于未确认的 AI 补全、假设或开放建议。不得将其用于已确认或已基线的需求、实现和验收。

## 来源规则

每个 `SRC` 至少包含：

- `Document: DOC-xxx`
- `Locator: 页码、章节、行号、时间戳、消息 ID 或其他可复核位置`
- `Excerpt: 保持原意的短原文`
- `Evidence-Type: Requirement、Decision、Observation、Regulation、Research 或 Test`

来源优先级不得简单按时间排序。分别判断目标需求证据、现状证据、外部约束证据和参考意见。代码和测试属于现状证据；用户明确确认属于目标决策证据；法规属于外部约束，但必须核实适用性。

推断与建议可以通过 `Derived-From` 表示启发依据，但这种关系不等于“原始需求明确要求”。经用户确认后，新增确认 `SRC` 和 `DEC`，再将建议转为正式条目。

## 主链和扩展关系

主链：

```text
DOC → SRC → REQ → IMPL
                  REQ → AC
```

扩展字段：

- `Implements`：实现对应需求。
- `Verifies`：验收对应需求，可同时列出实现 ID。
- `Derived-From`：归纳、推断或建议的依据。
- `Depends-On`：前置依赖。
- `Conflicts-With`：冲突对象，必须同时建立 `CFL` 条目。
- `Supersedes`：新版本替代旧条目，不删除旧条目。
- `Mitigates`：控制措施对应风险。
- `Scheduled-In`：需求或实现对应路线阶段。
- `Goal-Ref`：需求回指产品目标（`GOAL-xxx`），治理模式下 `REQ` 必填。
- `Default-If-Undecided`：未决时默认执行的确定性动作，治理模式下 `CFL`、`OPEN` 必填。

治理字段（可选，长期治理时填写）：

- `Authority-Level`：`Frozen` / `Contract` / `Working`，决定谁能修改该条目。
- `Owner-Agent`：记录作者或会话（仅作辅助，不作为授权依据）。
- `Invalidation-Condition`：`When <可判定条件>` 或 `Never`；前提失效时条目自动降级。

所有引用必须指向已定义 ID。除 `Supersedes` 的历史跨版本引用外，不允许悬空引用；跨版本引用必须注明目标版本。

## 目标层与分解

`GOAL → REQ → IMPL / AC` 构成从目标到实现的分解链：

```text
GOAL-001 ← Goal-Ref ← REQ-F-001 → IMPL-001
                              └→ AC-001
```

- 每条有效 `REQ` 至少回指一个 `GOAL`；缺失时无法判断该需求是否服务当前目标。
- 变更影响分析先沿 `Goal-Ref` 找同目标需求，再沿 `Depends-On` 与 `Implements`/`Verifies` 向下遍历。
- 目标本身属于冻结层，只能由人类仲裁者通过提案修改。

## 与公司流程衔接

使用可选 `External-Refs` 保存外部链接或编号，例如需求单、评审记录、设计稿、开发任务、代码提交、测试执行、构建版本、发布单、事故单和指标看板。仅建立映射，不复制或接管外部系统的状态。

将文档状态与工作状态分开：`Draft／Review／Baseline` 描述文档；开发中、测试中、已发布等状态仍由公司权威系统管理。小变更可以简化会议和文字，但不得省略来源、影响分析、验收和变更记录。

发布后通过 `External-Refs` 关联实际指标、用户反馈和事故，将结果回写到目标评估与后续变更，不以“文档已基线”代替“产品已验证”。

## Excel 工作簿结构

| 工作表 | 最少字段 |
|---|---|
| `Sources` | DOC、标题、版本、日期、来源类型、保密级别、定位方式 |
| `Source_Fragments` | SRC、DOC、Locator、Excerpt、Evidence-Type |
| `Requirements` | REQ、类型、标题、正文摘要、理由、状态、来源、路线 |
| `Implementations` | IMPL、Implements、方法、理由、备选、异常、状态、来源 |
| `Acceptance` | AC、Verifies、前置条件、步骤、预期结果、状态、来源 |
| `Trace_Links` | From、Relation、To、直接来源、备注 |
| `Decisions` | DEC、决策、理由、确认来源、状态、日期 |
| `Risks_Conflicts` | ID、类型、对象、严重度、缓解或解决方式、状态 |
| `Open_Items` | OPEN、问题、阻塞范围、负责人、期限、状态 |
| `Roadmap` | RM、阶段、需求、依赖、准入、退出、状态 |
| `Changes` | CHG、旧版本、新版本、影响 ID、原因、批准、日期 |
| `Quality_Report` | 检查项、结果、错误、警告、检查时间、Markdown 哈希 |

## 双向追溯检查

- 正向：每个有效 SRC 被使用，或具有明确未采用理由。
- 反向：每个已确认 REQ、IMPL、AC 至少能回溯到一个 SRC。
- 实现覆盖：每个有效 REQ 至少有一个 IMPL，或标记明确的人工流程实现。
- 验收覆盖：每个有效 REQ 至少有一个 AC。
- 路线覆盖：纳入交付路线的 REQ 必须关联 RM，并检查依赖是否同阶段或更早完成。
- 决策覆盖：存在争议的取舍必须关联 DEC；未决策时关联 OPEN 或 CFL。

覆盖率必须以有效条目为分母，同时单独列出废弃和未采用项，不得通过删除难追溯条目提高比例。
