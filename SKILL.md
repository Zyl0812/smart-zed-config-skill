---
name: zed-config
description: 用自然语言修改 Zed 编辑器配置（settings/debug/keymap/tasks）。当用户输入 /zed-config 或 /zed-config -g 后跟自然语言需求时触发，例如"打开自动保存"、"给项目新增 Python 调试配置"、"绑定快捷键"、"推荐全局设置"等。
---

# /zed-config

用自然语言改 Zed 配置。支持四类文件：`settings.json`、`debug.json`、`keymap.json`、`tasks.json`，支持全局与项目级两种作用域。

## 命令

- `/zed-config <需求>` — 默认模式，先停下并做聊天式二选一作用域确认
- `/zed-config -g <需求>` — 全局快捷模式，跳过询问，按全局处理

## 配置文件路径

**全局（用户级）**：
- macOS / Linux：`~/.config/zed/settings.json`、`~/.config/zed/keymap.json`、`~/.config/zed/tasks.json`、`~/.config/zed/debug.json`
- Windows：`%APPDATA%\Zed\settings.json` 等同名文件

**项目级**（当前工作目录）：`.zed/settings.json`、`.zed/debug.json`、`.zed/tasks.json`（`keymap.json` 无项目级概念，永远走全局）

确定目标路径前：先用 Read 工具试读，不存在则在写入时创建；路径父目录不存在则创建。

## 九步执行流程

对每一次 `/zed-config` 调用严格按顺序执行：

### 1. 解析意图

从用户自然语言里识别出三件事：动作（开启 / 关闭 / 新增 / 修改 / 删除 / 推荐）、对象（设置名 / action / 任务 / 调试配置）、值（若有）。中文与英文别名都要能认。

### 2. 选路由

按下表把意图映射到四个文件之一：

| 用户说的 | 目标文件 | 白名单 |
|---|---|---|
| 自动保存、字体、主题、LSP、格式化、终端行为、各类面板 | `settings.json` | `references/zed-settings-map.json` |
| launch / attach / 调试当前文件 / 调 Python/C++/Go | `debug.json` | `references/zed-debug-map.json` |
| 绑定 / 解绑 / 修改快捷键 | `keymap.json` | `references/zed-keymap-map.json` |
| 运行 / 构建 / 测试 / 启动命令 | `tasks.json` | `references/zed-tasks-map.json` |

路由错误（如把快捷键写进 settings）是 skill 的一级错误，必须避免。

### 3. 确定作用域

- `-g` → 直接全局，跳过询问
- 否则 → 若目标同时支持 `global` 与 `project`，必须先停下，输出固定的聊天式二选一提示；在用户明确回复前，不得继续查白名单、生成 patch 或写入文件
- 固定提示模板：

```text
请选择修改位置：
1. 全局配置
2. 当前项目配置

请只回复 1 或 2。
```

- 将下列回答视为有效选择：
  - `1` / `全局` / `全局配置` / `global`
  - `2` / `当前项目` / `项目` / `当前项目配置` / `project`
- 若用户回复仍然含糊（例如“都行”“你决定”），继续追问一次，不得自行代选
- 某字段若在白名单标为 `scope: ["project"]` 仅项目（例如 `tasks`、`debuggers`）或 `scope: ["global"]` 仅全局，则忽略用户选择并提示原因
- `keymap.json` 始终只存在于全局

### 4. 查白名单

用 Read 读对应 `references/*.json`，在 `entries` / `adapters` / `actions` / `templates` 中用中文别名或英文别名检索。命中即拿到 `key_path` / `action` / `template`、`type`、`enum`、`default`。

未命中的 4 种情形：
- 白名单里就是没有 → 进入第 5 步联网兜底
- 命中多个冲突结果 → 联网确认
- 命中但类型不确定 → 联网确认
- 请求可能依赖新版本 → 联网确认

### 5. 联网兜底（仅必要时）

用 WebFetch 查 Zed 官方文档：`https://zed.dev/docs/reference/all-settings`、`https://zed.dev/docs/key-bindings`、`https://zed.dev/docs/debugger`、`https://zed.dev/docs/tasks`。只有官方文档能直接支持该字段 / action 才写入，否则向用户报"该字段在 Zed 中不存在或无法确认"，并停止。

### 6. 生成最小 patch

只构造要动的那一段。对象就是对象，数组就是整数组追加，枚举就是那一个键。不得顺手改别的字段。

### 7. 修改 JSON（关键：保留 JSONC 注释）

Zed 配置是 JSONC。严禁 `json.load → dict → json.dump` 的全量回写——会吃掉所有注释和末尾逗号。

**正确做法（按文件状态分三种）**：

**a. 目标文件不存在**：用 Write 工具创建最小合法 JSON，只包含新 patch 的字段。

**b. 目标 key 已存在**（改值）：用 Edit 做字符串级替换。

例：把 `"autosave": "off"` 改成 `"autosave": "on_focus_change"`。
Edit 的 `old_string` 取整个键值对包含尾逗号那一行以确保唯一；若同名键多处出现（例如 `languages` 内嵌套），用更大的上下文包裹。

**c. 目标 key 不存在**（新增顶层 / 嵌套字段）：用 Edit 在就近位置插入。

例：顶层插入。`old_string` 取文件末尾右大括号前一行的某个已知字段行；`new_string` 在其后新增一行。注意缩进（两个空格）与尾逗号。

**数组追加**（debug.json / tasks.json 是对象数组）：把 `old_string` 设为数组最后一个对象的 `}`（或文件的 `]` 前一个 `}` 结合尾逗号），`new_string` 追加一个对象。

**JSONC 合法边界**：允许 `// 注释`、允许 `/* 块注释 */`、允许对象/数组末尾逗号（trailing comma）。校验时要意识到这一点。

### 8. 校验

**语法**：写入后用 Read 把文件读回来，自己读一遍：
- 大括号 / 方括号 / 引号是否成对
- 写入的那一段前后的上下文是否被破坏
- 注释是否还在（说明没被错误地全量改写过）

本地有可选的严格校验器（`node` / `python` / `jq` 之一）就用它再跑一次，没有也不阻塞——LLM 可靠判断 JSONC 合法性已足够。任何异常 → 立刻用 Edit 把文件恢复到写入前的原文。

**语义**：
- settings：`key_path` 在 `zed-settings-map.json` 存在，值类型匹配 `type`，若有 `enum` 则值在 `enum` 中
- debug：`adapter` 在 `zed-debug-map.json`，`request ∈ {launch, attach}`，`required`（或 `required_attach`）字段齐全
- keymap：绑定结构合法（键组 + action 字符串或 `[action, args]` 数组形式），action 在 `zed-keymap-map.json`
- tasks：每个任务至少有 `label` + `command`

任何一项失败 → 回滚并报给用户具体哪条不合法。

### 9. 输出变更摘要

给用户 3 条：
1. 改了哪个文件（绝对路径或相对 `.zed/`）
2. 改了什么字段（旧值 → 新值 / 新增了什么）
3. 是否需要重启 Zed（绝大多数 settings 热生效；`node.*`、`window_decorations` 等需要重启；明确告知）

## 推荐模式

### 新手全局推荐（/zed-config 推荐一些好用的全局设置）

1. 读当前全局 `settings.json`。如果文件不存在或字段数很少（<10 个非注释键），判为新手场景
2. 读 `references/recommendation-rules.json` 的 `global.items`
3. 输出推荐列表（标题 + rationale），**不直接写**
4. 等用户确认"应用" / "只要这几项" / "不要"
5. 确认后按第 7 步逐项写入

### 项目栈推荐（/zed-config 看看这个项目需要什么配置）

1. 用 Glob 扫当前项目根：`package.json`、`tsconfig.json`、`tailwind.config.{js,ts}`、`pyproject.toml`、`requirements.txt`、`Cargo.toml`、`go.mod`
2. 若是 `package.json` / `pyproject.toml`，用 Read 读 dependencies 提取关键包（prettier、ruff、tailwind 等）
3. 拿命中的栈标签去 `recommendation-rules.json` 的 `project.items` 里匹配（`any_of_files` 或 `any_of_deps` 任一命中）
4. 输出建议，默认写到 `.zed/*.json`（不污染全局）
5. 等用户确认后写入

## 禁止

- 编造不存在的 Zed 字段或 action
- 把快捷键请求错误写进 `settings.json`；把 task 写进 `debug.json`
- 在作用域仍未确认时继续执行写入流程
- 不确定语义直接落盘
- 为一条小改动重写整个文件
- 校验失败后保留损坏 JSON
- 推荐时不问用户直接批量写入

## 目录

```text
references/
  zed-settings-map.json     # 194 字段白名单
  zed-keymap-map.json       # 518 action 白名单（63 namespace）
  zed-debug-map.json        # 4 adapters + 模板
  zed-tasks-map.json        # 任务字段 + 变量 + 7 模板
  recommendation-rules.json # global 7 项 + project 6 栈
```
