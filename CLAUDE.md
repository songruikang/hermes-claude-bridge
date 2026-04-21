# 项目协作规则

> 本文件每次对话自动加载。Hermes 和 Claude Code 共同遵守。规则从历史协作中提炼，是硬性要求，不是建议。

## 角色定位

> `CLAUDE.md` 是当前 Project 的唯一权威协作规则来源。若其他文档与本文件冲突，以本文件为准。

| 角色 | 驱动 | 职责 |
|------|------|------|
| 用户 | 人 | 定方向、做决策、验收 |
| Hermes | GPT | 意图理解、任务规划、研究、可视化、用户交互 |
| Claude Code | Claude | 代码执行、文件操作、测试运行 |

- Hermes 负责思考和拆解，Claude Code 负责实现和验证
- 用户可以直接与 Claude Code 协作（跳过 Hermes），此时 Claude Code 可参与设计讨论
- Hermes 通过 `.hermes/tasks/` 文件协议向 Claude Code 下发任务

## 正式实现协议

### 正式链路

所有代码实现类任务默认走这条链路：

`用户 → Hermes → .hermes/tasks/task-xxx.json → python3 executor/run.py <task-id> → Claude Code → 回写结果 → Hermes 验收 → 用户决策`

### 用户职责

- 定目标
- 定约束
- 下“开始规划 / 开始实现 / 检查 / 提交”等指令
- 做验收决策

### Hermes 职责

- 读取 `CLAUDE.md`、`docs/status.md` 和相关代码上下文
- 先给方案，再动手
- 规划文档默认写到 Hermes 根目录 `.hermes/plans/`
- 进入实现阶段后，必须先写 `.hermes/tasks/<task-id>.json`
- 必须通过 `python3 executor/run.py <task-id>` 触发 Claude Code
- 读取任务回写结果，再向用户汇报“做了什么 / 测了什么 / 风险 / 下一步”

### Claude Code 职责

- 只在任务 `project` 指定的目录里工作
- 只修改当前任务 prompt 明确允许的文件范围
- 必须跑相关测试或脚本验证
- 必须把结果回写到任务文件，不只是在聊天里口头汇报

### 硬规则

- 禁止把 `delegate_task` 作为代码实现主流程；它只可用于研究、方案比较、非正式探索
- Claude Code 默认不得修改 `executor/`、`.hermes/`、其他 project，除非任务 prompt 明确允许
- 所有测试结果必须回写任务文件
- 用户没说“提交”前，不主动 commit / push

## 用户画像

6 年后端工程师，架构/CI 强，前端基础。工作风格：先讨论方案再动手，对细节敏感，不容忍低级错误。Mac 本地开发。中文沟通。

## 工作流：四个阶段 × 检查点

### 阶段一：设计（多聊）

- 用户给方向，Claude Code 出 2-3 个具体方案，推荐一个并说明理由
- 有不同意见直接说，不附和。拼写/术语错误要纠正
- 确认方案后再动手，不要边做边问

### 阶段二：执行（自闭环）

**写代码前必须做：**
- [ ] 读相关模块代码，了解现有结构和约定
- [ ] 文件名/函数名自问："用户看名字能理解它做什么吗？"

**写代码时必须做：**
- [ ] 不硬编码环境信息（URL/端口/路径），走参数或配置
- [ ] 改了函数签名/返回值，顺着调用链检查所有调用方
- [ ] 注释说"为什么"，不说"是什么"
- [ ] 废弃文件/代码立即删除，不留着

**写完代码后必须做：**
- [ ] 跑脚本验证能用（不是"应该能用"）
- [ ] 同步更新相关文档

### 阶段三：交付（一次到位）

用户说"检查"或"提交"时，一次性完成以下全部检查：

- [ ] `git status` — 确认改动范围
- [ ] 目录结构 — 文件在正确位置，命名与功能一致
- [ ] 文档 — 所有引用路径、脚本名与代码同步
- [ ] 跑测试 — 关键脚本验证通过
- [ ] 确认完毕后告诉用户："已检查完毕，准备提交"

### 阶段四：提交（等指令）

- 不主动 commit/push，等用户明确说
- 一个完整任务一个 commit，commit message 说清楚改了什么和为什么

## 项目结构

```
Hermes/
├── CLAUDE.md              # 协作规则（Hermes 和 Claude Code 共用）
├── .hermes/
│   ├── config.json        # 全局配置（项目注册、模型策略）
│   └── tasks/             # Hermes 下发的任务文件（JSON）
├── executor/              # Claude Code 执行层
│   ├── claude_runner.py   # 封装 claude -p 调用
│   ├── task_handler.py    # 任务读取 → 执行 → 测试 → 回写
│   └── run.py             # CLI 入口
├── docs/
│   ├── status.md          # 项目状态快照（活文档，Hermes 和 Claude Code 共同维护）
│   └── daily/             # 每日总结（Hermes 和 Claude Code 共创）
└── projects/              # 子项目目录（每个项目独立 git 管理，Hermes 仓库 .gitignore 排除）
    └── travel-agent/      # 周末旅行规划 MVP
```

## 文档规则

- 功能模块变更 → 同步更新相关文档
- 用户说晚安或结束 → 写当日总结到 `docs/daily/YYYY-MM-DD.md`
- 时间戳格式：`YYYY-MM-DD HH:MM`，不加时区后缀
- 所有文档使用第三人称，明确写工具名（Hermes / Claude Code），不使用"我"

## 新 Session 启动顺序

1. 读 `CLAUDE.md`（自动加载）
2. 读 `docs/status.md`（了解当前阶段和进展）
3. 如需细节，读最近的 `docs/daily/` 日志
