# smart-zed-config

> [English](./README.md) · **中文**

一个给 Claude Code / Codex 等 agent 使用的 skill —— 用自然语言修改 [Zed](https://zed.dev) 编辑器配置。不用再翻文档查字段名、手写 JSON，说一句话就行。

```text
/zed-config 帮我打开自动保存
/zed-config -g 帮我开启保存时自动格式化
/zed-config 把 Claude Agent 新线程绑定到 ctrl+shift+c
/zed-config 给当前项目新增一个 Python 调试配置
/zed-config 推荐一些好用的全局设置
/zed-config 看看这个项目需要什么配置
```

---

## 1. 能做什么

`/zed-config` 把自然语言需求正确路由到对应的 Zed 配置文件，并做**最小修改**——保留你原有的 JSONC 注释和其他字段。

| 你说的 | 落到哪 | 举例 |
|---|---|---|
| "自动保存"、"字号"、"主题"、"LSP" | `settings.json` | 打开自动保存 → `"autosave": "on_focus_change"` |
| "调 Python 当前文件"、"launch"、"attach" | `debug.json` | 追加一条 `Debugpy` launch 配置 |
| "绑定 / 解绑 / 修改快捷键" | `keymap.json` | 插入 `"ctrl-shift-c": "agent::NewThread"` |
| "运行 / 构建 / 测试 命令" | `tasks.json` | 追加一条 `cargo build` 任务 |

核心特性：

- **两种作用域**：全局（用户级，如 `~/.config/zed/settings.json`）或项目级（`.zed/settings.json` 等）。`-g` 跳过询问直接按全局处理。
- **白名单优先，联网兜底**：本地索引了 194 个 settings 字段、518 个 keymap action、4 个 DAP adapter、7 个任务模板。只有当需求不明确时才会查 Zed 官方文档。
- **JSONC 安全修改**：字符串级最小替换，不全量回写。注释、末尾逗号、原有格式都会保留。
- **两档推荐**：
  - **全局推荐**——面向新手开箱：自动保存、保存时格式化、相对行号等低风险项，列出来等你确认才写。
  - **项目推荐**——扫 `package.json` / `tsconfig.json` / `pyproject.toml` / `Cargo.toml` / `go.mod` 识别栈，匹配规则后建议写入 `.zed/`。
- **零运行时依赖**：Claude 用 Read / Edit / Grep / Glob / WebFetch 就够了。不需要装 Python、Node、jq。

---

## 2. 安装

skill 要放在 `~/.claude/skills/<名字>/` 下。三选一：

### 方案 A：直接拷贝（简单，更新要手动重拷）

```bash
cp -r /path/to/smart-zed-config "$HOME/.claude/skills/zed-config"
```

### 方案 B：克隆（`git pull` 即可更新）

```bash
git clone https://github.com/Zyl0812/smart-zed-config-skill "$HOME/.claude/skills/zed-config"
```

### 方案 C：Windows 目录软链（跟随本地仓库走）

```cmd
mklink /J "%USERPROFILE%\.claude\skills\zed-config" "D:\path\to\smart-zed-config"
```

装完后重启 Claude Code，或执行 `/reload-plugins`。

### 可选：注册为真正的斜杠命令

想让 `/zed-config ...` 变成一等斜杠命令（而不仅依赖自然语言触发），在 `~/.claude/commands/zed-config.md` 放一行：

```markdown
Invoke the zed-config skill with this request: $ARGUMENTS
```

---

## 3. 使用示例

装完之后，以下方式都能触发：

```text
# 自然语言（匹配 SKILL.md 的 description）
> 帮我把 Zed 的自动保存打开

# 伪命令风格（文档写法）
> /zed-config 打开自动保存

# 显式调用
> 用 zed-config 这个 skill 把 ctrl+shift+c 绑定到新建 Agent 线程
```

### 示例一：改单个字段

```text
> /zed-config 帮我打开自动保存

请选择作用域：
  1. 全局配置
  2. 当前项目

> 1

✓ 已修改 ~/.config/zed/settings.json
  - autosave: "off" → "on_focus_change"
无需重启。
```

### 示例二：项目级智能推荐

```text
> /zed-config 看看这个项目需要什么配置

检测到：TypeScript + Tailwind CSS + Prettier

建议写入 .zed/settings.json：
  • TS/TSX/JS 的 formatter 指向 prettier，保存时格式化
  • HTML/TSX 的 language_servers 追加 tailwindcss-language-server

是否全部应用？[y/n]
```

### 示例三：新手全局推荐包

```text
> /zed-config -g 推荐一些好用的全局设置

为您推荐 7 个低风险配置：
  • 失去焦点时自动保存
  • 保存时自动格式化
  • 相对行号
  • 开启代码连字
  • 退出前确认
  • 换行参考线 100
  • 保存时去行尾空白 + 补末尾换行

全部应用 / 挑几个 / 取消？
```

---

## 安全保障

skill 会**拒绝**做这些事：

- 编造白名单与官方文档都没有的 Zed 字段
- 把快捷键请求写进 `settings.json`，或把任务写进 `debug.json`（路由错误）
- 校验失败还保留损坏的 JSON——会立即回滚
- 未经你确认就批量写入推荐项

---

## 仓库

- 源代码：<https://github.com/Zyl0812/smart-zed-config-skill>
- Agent runbook：[`SKILL.md`](./SKILL.md)
- 白名单：[`references/`](./references/)

---

## 许可

见仓库根目录。
