# complete-product-specification / 完全产品说明文档

> 给产品文档装上“来龙去脉”：需求从哪来、为什么这样做、怎么验收、改了会影响谁。

## 为什么会有这个 Skill

这个规范不是先从理论里设计出来的，而是被文档开发过程中的坑反复磨出来的。

一个产品做到后面，常见的情况是：最初为什么这么定，已经没人说得清；新需求和早期决策打架，但没人知道冲突点在哪；AI 补了一段看起来合理的方案，却找不到出处；Markdown、Word 和 Excel 各改各的，版本越走越散；等要发布或复盘时，才发现“文档里有”和“事实成立”之间差了一大截。

所以这个 Skill 想解决的不是“怎么把文档写漂亮”，而是让文档能长期被信任：

- 每条关键内容都能追溯回原始需求。
- 每个功能都说明为什么这么做、怎么实现、怎么验收。
- AI 可以补全，但必须承认这是推断或建议。
- 新增核心需求前，先看它会不会撞上已有设计。
- 主文档和派生文件不各自漂移。

开发理由一句话：因为踩了很多文档开发前后冲突坑，所以整了这套规范。

## 它适合什么时候用

比较适合这些场景：

- 从零建立一份完整、可维护的产品说明文档。
- 把散落的 PRD、会议记录、聊天记录、原型、代码和测试资料整理成统一基线。
- 补齐功能实现理由、技术路线、异常流程、安全论证或验收标准。
- 审计既有文档里的来源断链、前后矛盾、模糊承诺和缺失边界。
- 新增或修改核心需求前，做影响范围与冲突分析。
- 需要让 AI 后续继续基于这份文档工作，而不是每次都重新理解产品。

## 它不适合什么时候用

它不是所有写作任务的默认答案。下面这些场景通常不需要整套流程：

- 简单的产品介绍或宣传文案。
- 单页 PRD、轻量功能说明。
- 头脑风暴阶段的快速想法记录。
- 只解释某段代码或某个孤立功能。

如果你明确想用完整规范处理这些内容，它也可以执行，但代价是流程会更重。

## 工作方式

核心思路是把产品文档从“一篇长文”变成“可追溯的知识网络”。

```mermaid
flowchart LR
    A[原始材料] --> B[来源登记 SRC]
    B --> C[需求 REQ]
    C --> D[实现 IMPL]
    C --> E[验收 AC]
    D --> F[风险 / 冲突 / 决策]
    E --> G[追溯矩阵]
    F --> G
    C --> H[路线安排]
    D --> H
    G --> I[DOCX / XLSX 对外交付（按需）]
```

典型流程是：

1. 登记原始材料，保留来源位置和短摘录。
2. 把复合段落拆成可验证的需求条目。
3. 为需求补充实现方法、技术取舍、异常处理和验收标准。
4. 标记决策、假设、推断、建议、风险和冲突。
5. 做双向追溯检查，确认没有断链。
6. 默认生成并维护机读视图；需要正式对外交付时，再派生 DOCX 和 XLSX。
7. 后续变更先做影响报告，确认后再更新基线。

## 双视图与多 Agent 治理

默认文档的主要读者是 AI Agent，人只在决策、交接或对外交付时阅读。因此默认拆成两套同源视图，并把长期维护的“不擅自改动”做成可检查的约束：

- **目标冻结**：`GOAL.md` 与 `spec/` 对执行 Agent 只读，只能提交 `proposals/PROP-xxx.md`。
- **写入分层**：`work/` 自由读写；`proposals/` 可新增；`CHANGELOG.md` 只追加。
- **可机检的违规**：`validate_traceability.py --governance` 检查状态越级、缺 `Goal-Ref`、未决项缺默认行为；`check_change_guard.py` 检查受保护层改动是否有提案与 CHG、历史行是否被改写。
- **状态封闭枚举与不变式**：未确认的需求不得配有已确认的实现或验收。
- **权威顺序**：用户确认 > 契约层 > 来源材料 > 代码现状 > 历史文档。

分档：单 Agent 用轻量档（目标冻结 + 只读约定 + 提案 + 追加日志）；多 Agent 并行或对外交付用完整档（加权限矩阵、仲裁者、git 门禁与定期巡检）。协议细节见 `references/governance.md`。

## 关键概念

| 概念 | 作用 |
|---|---|
| `SRC` | 原始材料中的有效片段，保留来源和位置 |
| `REQ` | 需求条目，说明“必须做什么”和“为什么做” |
| `IMPL` | 实现条目，说明技术方案、取舍和异常处理 |
| `AC` | 验收条目，说明怎么判断功能确实成立 |
| `DEC` | 已确认决策，保留理由和确认来源 |
| `INF` / `REC` | AI 补全的推断或建议，确认前不能冒充事实 |
| `CFL` | 冲突记录，不能静默覆盖旧决策 |
| `RM` | 路线阶段，关联需求、依赖和准出条件 |
| `GOAL` | 产品目标条目，需求通过 `Goal-Ref` 回指，防目标漂移 |

## 默认交付

默认交付**机读视图**（面向 Agent，小而确定）：

- `INDEX.md`：入口索引与写入权限
- `GOAL.md`：目标、范围、红线、权威顺序、状态枚举（冻结层）
- `spec/<域>.md`：契约条目（REQ / IMPL / AC / DEC / CFL / OPEN）
- `CONSTRAINTS.md`：负向约束清单

需要给人类阅读或对外交付时，再生成**人读视图**（一页看懂 + 需求 + 架构 + 实现思路 + 数据 + 非功能 + 决策风险）；明确要求正式交付时才派生：

- `完全产品说明文档_<产品名>_v<版本>.md`
- `完全产品说明文档_<产品名>_v<版本>.docx`
- `需求追溯矩阵_<产品名>_v<版本>.xlsx`

两套视图同源：事实只在契约层登记一次，其他位置只写引用，不复述。Markdown 是事实源，DOCX 与 XLSX 只是派生视图。若公司已有权威 PRD 或需求平台，应把那套系统作为上游权威源，本 Skill 不反向接管。

## 安装

将本目录复制到 WorkBuddy 用户级 Skill 目录：

```bash
cp -r complete-product-specification ~/.workbuddy/skills/
```

Windows 下通常是：

```text
C:\Users\<用户名>\.workbuddy\skills\complete-product-specification\
```

安装后重启或开启新会话即可使用。

## 怎么触发

可以直接说：

- “使用完全产品说明文档，为 XX 建立完整产品说明文档和需求追溯矩阵。”
- “帮我审计现有产品文档的来源、冲突和追溯断链。”
- “新增一个核心需求，先做影响分析，不要直接改文档。”
- “把这份产品文档补全到可基线化状态。”
- “多个 Agent 长期维护同一份规格，按治理模式执行，禁止直接改契约层。”
- “检查这轮改动有没有越过目标冻结范围，有没有走提案制。”
- “把这个需求写成提案，不要直接修改冻结层，并在 CHANGELOG 追加记录。”

也可以使用这些触发词：

- 完全产品说明文档
- 完整产品规格
- 产品知识基线
- 需求追溯矩阵
- 产品文档补全
- 产品文档审计
- 核心需求冲突分析
- 多 Agent 协作维护
- 目标冻结
- 提案制
- 防止擅自改动

治理模式触发示例：

- “目标冻结下，检查这次提交是否触碰了受保护层。”
- “用提案制新增核心需求，由仲裁者审阅并合并。”
- “多个 Agent 并行修改前，先检查写入权限和权威顺序，防止擅自改动。”

## 追溯校验

Skill 自带一个只依赖 Python 标准库的校验器，用来检查文档结构、ID、来源、实现、验收和导出文件的 ID 一致性。

```bash
python scripts/validate_traceability.py <主文档.md>
```

常用参数：

```bash
# 基线化前执行更严格检查
python scripts/validate_traceability.py <主文档.md> --baseline

# 长期治理模式（检查 Goal-Ref、未决默认行为、状态越级、状态枚举）
python scripts/validate_traceability.py <主文档.md> --governance

# 比较 DOCX / XLSX 中是否缺失或多了 ID
python scripts/validate_traceability.py <主文档.md> --docx <正式文档.docx> --xlsx <追溯矩阵.xlsx>

# 跨文件引用（如 spec 文件的 Goal-Ref 指向 GOAL.md）
python scripts/validate_traceability.py <主文档.md> --include GOAL.md --governance

# 运行内置单元测试
python scripts/validate_traceability.py --self-test
```

治理模式下还可运行变更门禁，检查受保护层改动是否走了提案、`CHANGELOG.md` 是否被改写：

```bash
python scripts/check_change_guard.py --repo <仓库根> --base <基线提交>
python scripts/check_change_guard.py --self-test
```

默认模式保持向后兼容；`--governance` 仅对已迁移治理字段（如 `Goal-Ref`、`Default-If-Undecided`）的文档通过。

需要说明的是，校验器做的是结构和 ID 一致性检查。它不能替代事实核查、技术评审、安全测试或合规判断。

## 目录结构

```text
complete-product-specification/
├── SKILL.md
├── README.md
├── references/
│   ├── change-management.md
│   ├── document-structure.md
│   ├── governance.md
│   ├── quality-gates.md
│   ├── specification-template.md
│   └── traceability.md
├── templates/
│   ├── GOAL.md
│   ├── INDEX.md
│   ├── PROPOSAL.md
│   ├── CHANGELOG.md
│   ├── module-spec.md
│   └── human-view.md
└── scripts/
    ├── validate_traceability.py
    └── check_change_guard.py
```

## 设计边界

这个 Skill 的价值在于让文档变得可追溯、可审查、可维护，但它有几个明确边界：

- 不保证原始材料本身正确。
- 不自动证明架构可行或安全有效。
- 不替代法律、合规、安全或行业专家判断。
- 不把“文档已写完”当成“产品已验证”。
- 不在未确认的情况下覆盖旧基线或解决核心冲突。

如果你希望把它接入公司现有流程，可以通过 `External-Refs` 关联外部需求单、设计稿、开发任务、测试记录、发布单、指标看板和事故单；它负责建立映射，不负责接管外部系统。

## License

本项目使用 MIT License，详见 [LICENSE](LICENSE)。
