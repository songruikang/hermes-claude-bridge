# Hermes 项目状态

> 最后更新：2026-04-21 01:06

## 项目目标

构建 Hermes 私人管家 agent 系统。Hermes（GPT）负责思考规划，Claude Code 负责代码执行。未来对接微信、Web UI 可视化。

## 架构

```
用户 → Hermes(GPT) → executor → claude -p → 写代码/跑测试
                                     ↓
                              .hermes/tasks/ （文件协议）
```

- 正式协作规则以 `CLAUDE.md` 为准
- 任务协议：JSON 文件，Hermes 写入，executor 执行，Hermes 读取结果
- 执行策略：按需触发（Hermes 主动调用），不自动监听
- 验收流程：claude -p 写代码 → 跑 pytest → 结果回写 → Hermes 决策

## 关键决策

| 决策 | 选择 | 理由 |
|------|------|------|
| 任务粒度 | 默认文件级，可选功能级 | 省 token，Hermes 做拆解 |
| 任务消费 | 按需触发 | 现阶段最简，可演进 |
| 验收方式 | 跑测试 + Hermes 判断 | executor 不做决策 |
| 多项目 | 支持 | 任务文件带 project 字段 |
| 任务格式 | JSON | GPT 天然亲和 |

## 当前阶段

**阶段：executor 层搭建**

- [x] 验证 claude -p 调用链路可通
- [x] 清理无效 ANTHROPIC_API_KEY
- [x] 完成 executor 层设计（docs/superpowers/specs/2026-04-20-executor-layer-design.md）
- [x] 建立项目文档体系（CLAUDE.md + status.md + daily/）
- [x] 实现 executor 三个模块（claude_runner / task_handler / run.py）
- [x] 端到端验证：Hermes 写任务 → executor 执行 → 结果回写
- [x] 建立 .hermes/config.json 和示例任务

## 子项目

| 项目 | 状态 | 说明 |
|------|------|------|
| projects/travel-agent | MVP 完成 | 周末旅行规划演示，Hermes 生成，独立 git 管理 |
