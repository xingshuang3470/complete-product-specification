# 规格索引（入口）

> 新 Agent 先读本文件，再读 `GOAL.md`、本域 `spec/`、`CHANGELOG.md` 最近条目。

## 文件与写入权限

| 路径 | 内容 | 执行 Agent 权限 | 合并者 |
|---|---|---|---|
| `GOAL.md` | 目标、范围、红线、权威顺序、状态枚举 | 只读 | 人类仲裁者 |
| `spec/<域>.md` | 契约条目 | 只读 | 仲裁者 |
| `work/<域>.md` | 草稿、实现思路、`INF`/`REC` | 自由读写 | 无需合并 |
| `proposals/PROP-xxx.md` | 提案 | 可新增 | 仲裁者填写结论 |
| `CHANGELOG.md` | 变更记录 | 只追加 | 仲裁者 |
| `CONSTRAINTS.md` | 负向约束 `NEVER-xxx` | 只读 | 仲裁者 |

## 能力域索引

| 域 | 契约文件 | ID 区间 | 对应代码目录 | 主要需求数 |
|---|---|---|---|---|
| 教材数字化 | `spec/digitalization.md` | REQ-F-001~005 | `ocr_pipeline/`、`gui/pages/ocr_page.py` | 5 |
| 学习对话 | `spec/dialogue.md` | REQ-F-010~015 | `gui/core/chat_service.py` | 6 |

## 快速入口

- 目标与红线：`GOAL.md`
- 未决项：`spec/<域>.md` 中的 `OPEN-*`、`CFL-*`
- 最近变更：`CHANGELOG.md`
- 校验命令：`python scripts/validate_traceability.py <文件> --governance`
