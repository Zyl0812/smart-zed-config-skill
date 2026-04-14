# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 仓库性质

这是一个 **skill 仓库**，不是普通应用代码库。仓库产出的是一个给 Claude Code / Codex 等 agent 使用的 skill：`/zed-config`，用自然语言修改 Zed 编辑器配置。

skill 入口：`SKILL.md`（YAML frontmatter + agent 可直接执行的九步 runbook，涵盖命令、作用域、路由、白名单、校验规则）。
远端：https://github.com/Zyl0812/smart-zed-config-skill

目前状态：
- `references/` 5 份白名单均已填充（settings 194 字段 / keymap 518 action / debug 4 adapters / tasks 7 模板 / recommendation global 7 + project 6）
- `SKILL.md` 是 agent 可直接执行的九步 runbook
- `scripts/*.py` 仍是骨架（未来 CI/CLI 的占位），agent 不依赖
- 仓库根目录的 `zed_default_settings.json` / `zed_default_keymap.json` 保留为上游来源

**运行时依赖**：零。agent 用 Read / Edit / Grep / Glob / WebFetch 就能完成 `/zed-config` 的所有步骤。用户下载 skill 无需安装 Python / node / jq。

**后续演进**：Zed 升级时重跑 JSONC 解析再生成 `settings-map` / `keymap-map`；`debug-map` / `tasks-map` / `recommendation-rules` 需要手工增补新 adapter / 模板。

## 架构

一次 `/zed-config <需求>` 调用的数据流固定为九步（详见 `SKILL.md`）：

```
用户需求
  └─ 解析意图（中文别名 / 英文别名）
     └─ 决定落到哪一类文件      ← SKILL.md 路由表
        settings.json | debug.json | keymap.json | tasks.json
     └─ 决定作用域               ← -g 跳过询问
        全局（用户级） | 项目级（.zed/）
  └─ 查白名单                    ← references/ 五个 JSON
     未命中 → 联网兜底（Zed 官方文档；否则拒绝写入）
  └─ 生成最小 patch → 写入       ← 直接用 Edit 做 JSONC 字符串级修改
  └─ 校验                        ← 读回自检 + 白名单交叉引用
     语法 / 类型 / 枚举 / 结构 / 最小必填；失败必须回滚
  └─ 输出变更摘要
```

两条跨文件一致性约束：

1. **路由 ↔ 白名单一一对应**：`settings.json` 路由的需求必须能在 `zed-settings-map.json` 命中；错路由（把快捷键写进 settings、把 task 写进 debug）是错误。
2. **推荐系统两档**：`recommendation-rules.json` 的 `global` 面向新手开箱，默认写用户级；`project` 由 `detect_project_stack.py` 识别栈后匹配，默认写 `.zed/`，不得污染全局。

## 编辑本仓库时的要点

- 扩字段：按 `references/*.json` 里 `$entry_shape` / `$task_shape` / `$shape` 的形状追加到 `entries` / `actions` / `adapters` / `templates` / `items`，保持 schema 一致。每条尽量带 `docs` 链接，便于将来核验。
- 实现脚本：签名已在 docstring 里约定，先补实现再动签名；跨脚本契约（例如 `validate_semantics(kind, data)` 的 `kind ∈ {settings, debug, keymap, tasks}`）不要擅自改。
- 修改 skill 行为：改 `SKILL.md`；`description` 字段是 agent 触发依据，改动要谨慎。
- 不要在本仓库里放 Zed 的真实配置样例落盘——这里只是 skill 的源码，不是使用方的 `.zed/`。

## 常用命令

当前无构建 / 测试工具链。`scripts/` 只是 Python 模块（Python ≥ 3.10，使用了 `tuple[...] | None` 语法），目前没有 CLI 入口。后续若添加测试或 CLI，再在此处补充。
