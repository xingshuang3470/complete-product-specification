---
document_id: CPS-PRODUCT
product: 产品名称
version: 0.1.0
status: Draft
confidentiality: Internal
---

# Markdown 唯一事实源模板

复制本模板结构，不复制示例语义。将占位内容替换为具体产品信息；未确认内容保持 Draft 或 Proposed。条目字段使用英文固定键，正文使用产品团队所需语言。

# 完全产品说明文档｜产品名称

## 文档控制

- Document-ID: CPS-PRODUCT
- Version: 0.1.0
- Status: Draft
- Owner: 待填写
- Markdown-SHA256: 生成时填写
- Upstream-Authority: 公司权威 PRD／需求平台／本文件，按实际填写

## 修订与审阅记录

| 版本 | 日期 | 变更摘要 | 作者 | 审阅／批准 | 外部评审记录 |
|---|---|---|---|---|---|
| 0.1.0 | 待填写 | 初稿 | 待填写 | 待确认 | 待填写 |

## 摘要

说明问题、目标用户、产品方案、范围、关键约束、主要路线和当前结论。

## 关键词

关键词一；关键词二；关键词三。

## 阅读说明

解释“必须／应／可”、ID、状态、Trace、External-Refs 和 AI 补全标记。

## 目录

生成 DOCX 时创建可点击目录。

# 1. 引言
## 1.1 背景与问题
## 1.2 编写目的与读者
## 1.3 材料范围与方法
## 1.4 文档边界与限制

# 2. 产品目标与成功指标
## 2.1 业务与用户目标
## 2.2 指标、基线与目标值
## 2.3 测量方法与数据来源

# 3. 范围与非范围
## 3.1 本期范围
## 3.2 明确排除项及理由
## 3.3 后续候选范围

# 4. 原始需求与证据说明
## 4.1 材料覆盖声明
## 4.2 来源冲突与证据限制
## 4.3 未采用材料及理由

# 5. 干系人、用户和场景
## 5.1 角色、权限与责任
## 5.2 用户任务和使用环境
## 5.3 核心场景与用户旅程

# 6. 产品边界、上下文与约束
## 6.1 系统上下文和外部依赖
## 6.2 信任边界
## 6.3 技术、资源、组织与法规约束

# 7. 总体业务流程和信息流
## 7.1 主流程
## 7.2 备选与异常流程
## 7.3 状态和人工介入点

# 8. 产品能力地图与路线安排
## 8.1 能力域与需求映射
## 8.2 路线阶段、依赖和准出条件

# 9. 功能详细需求

## 9.1 能力域名称

#### REQ-F-001｜功能需求标题
- Status: Draft
- Rationale: 为什么需要，解决谁的什么问题。
- Statement: 可独立验证的强制性需求。
- Trace: SRC-001
- Goal-Ref: GOAL-001
- External-Refs: 公司需求单或任务编号，可留空

说明角色、前置条件、触发、主流程、备选流程、异常、后置条件、输入输出、权限、数据和状态。

#### IMPL-001｜功能实现标题
- Status: Draft
- Implements: REQ-F-001
- Method: 组件、算法步骤、数据、接口契约和状态变化。
- Rationale: 为什么采用该实现。
- Alternatives: 备选方案、未采用理由和适用边界。
- Exceptions: 超时、重复、并发、权限、部分成功和恢复。
- Trace: SRC-001
- External-Refs: 设计稿、技术方案、开发任务或代码编号，可留空

#### AC-001｜功能验收标题
- Status: Draft
- Verifies: REQ-F-001,IMPL-001
- Test: 前置条件、操作步骤、预期结果和测量方法。
- Trace: SRC-001
- External-Refs: 测试用例或测试执行编号，可留空

# 10. 技术架构与实现理由
## 10.1 总体架构与组件职责
## 10.2 关键算法、流程和状态机
## 10.3 技术路线、备选方案和取舍
## 10.4 技术债与演进约束

# 11. 数据、接口与状态设计
## 11.1 实体、字段与数据所有者
## 11.2 生命周期、保留、删除和迁移
## 11.3 接口、错误、幂等与兼容性
## 11.4 状态不变量与一致性

# 12. 非功能、安全、隐私与合规
## 12.1 性能、容量和可靠性
## 12.2 安全威胁、控制与验证证据
## 12.3 隐私、数据最小化与权限
## 12.4 适用法规及证据限制

#### REQ-NF-001｜非功能需求标题
- Status: Draft
- Rationale: 风险或业务理由。
- Statement: 数值、单位、测量条件和适用边界。
- Trace: SRC-002

#### IMPL-002｜非功能实现标题
- Status: Draft
- Implements: REQ-NF-001
- Method: 控制措施和验证方法。
- Rationale: 选择理由。
- Alternatives: 备选及取舍。
- Exceptions: 控制失效后的降级与恢复。
- Trace: SRC-002

#### AC-002｜非功能验收标题
- Status: Draft
- Verifies: REQ-NF-001,IMPL-002
- Test: 测试环境、负载、步骤、阈值和证据。
- Trace: SRC-002

# 13. 异常、边界、降级与恢复
# 14. 埋点、评估与实验
# 15. 验收、测试、发布与运维
## 15.1 验收与回归
## 15.2 发布、迁移和回滚
## 15.3 监控、告警和事故接口
## 15.4 发布后指标、反馈与价值验证

# 16. 变更、冲突、风险与未决决策

#### CFL-001｜冲突标题
- Status: Open
- Severity: Major
- Between: REQ-F-001,REQ-NF-001
- Description: 冲突及证据。
- Resolution: 待有权者决策。
- Trace: SRC-001,SRC-002

#### OPEN-001｜待确认标题
- Status: Open
- Severity: Major
- Question: 需要确认的问题。
- Owner: 待填写
- Trace: SRC-001

# 17. 结论与基线声明

明确当前为 Draft、Review 或 Baseline，并披露未解决事项。

# 参考文献

# 附录 A：术语
# 附录 B：来源登记册

#### DOC-001｜来源文档标题
- Title: 来源文档标题
- Version: 来源版本或日期
- Owner: 作者或说话人
- Location: 受控路径、链接或材料别名
- Confidentiality: Internal
- Evidence-Type: Requirement

#### SRC-001｜原始需求片段
- Document: DOC-001
- Locator: 页码、章节、行号、时间戳或消息定位
- Excerpt: 保持原意的短原文
- Evidence-Type: Requirement

#### DOC-002｜第二份来源文档标题
- Title: 第二份来源文档标题
- Version: 来源版本或日期
- Owner: 作者或说话人
- Location: 受控路径、链接或材料别名
- Confidentiality: Internal
- Evidence-Type: Observation

#### SRC-002｜约束或现状片段
- Document: DOC-002
- Locator: 精确位置
- Excerpt: 保持原意的短原文
- Evidence-Type: Observation

#### DOC-003｜用户确认记录
- Title: 用户确认记录
- Version: 确认日期
- Owner: 有权确认者
- Location: 受控消息或评审记录别名
- Confidentiality: Internal
- Evidence-Type: Decision

#### SRC-003｜决策确认片段
- Document: DOC-003
- Locator: 消息、时间戳或评审条目
- Excerpt: 有权者对决策的明确确认原文
- Evidence-Type: Decision

# 附录 C：推断、建议和决策

#### INF-001｜推断标题
- Origin: AI-supplement
- Status: Proposed
- Statement: 推断内容，不冒充事实。
- Derived-From: SRC-001
- Trace: SRC-001

#### REC-001｜建议标题
- Origin: AI-supplement
- Status: Proposed
- Statement: 建议内容及理由。
- Trace: NONE

#### DEC-001｜确认决策标题
- Status: Confirmed
- Decision: 已确认的选择。
- Rationale: 决策理由和取舍。
- Trace: SRC-003

# 附录 D：路线、风险与变更记录
# 附录 E：质量检查与导出一致性报告

## 治理字段与双视图

长期多 Agent 维护时，额外使用以下字段（完整协议见 `references/governance.md`）：

```text
#### REQ-F-010｜需求标题
- Status: Confirmed
- Authority-Level: Contract
- Goal-Ref: GOAL-001
- Invalidation-Condition: When 代码中不存在路径 gui/core/chat_service.py
- Owner-Agent: <会话或提交标识，仅作记录>
- Rationale: ...
- Statement: ...
- Trace: SRC-007

#### OPEN-001｜待确认标题
- Status: Open
- Severity: Major
- Default-If-Undecided: 冲突未决时按较严阈值执行
- Question: ...
```

- `Authority-Level`：`Frozen`（目标层）/ `Contract`（契约层）/ `Working`（工作层）。
- 机读视图优先：一页文档只放一个能力域，`REQ` / `IMPL` / `AC` 同域同文件；人读视图从契约层投影，不重复登记事实。
- 状态必须取自封闭枚举，语义见 `references/governance.md` §5。

## 使用注意

- 示例 ID 仅展示语法，实际文档按内容连续编号且不得重复。
- 示例中的 `SRC-003` 仅在有真实确认来源时创建；不得为了通过校验而虚构。
- 删除示例条目时同步删除引用；不得留下悬空关系。
- 新增 `External-Refs` 时只填真实外部编号或链接，不把外部状态复制为本地权威状态。
- 交付前运行校验脚本；模板本身包含占位内容，不代表可通过基线检查。
