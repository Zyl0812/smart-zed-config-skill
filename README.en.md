# smart-zed-config

> [中文（主页）](./README.md) · **English**

A skill for Claude Code / Codex style agents that lets you modify [Zed](https://zed.dev) editor configuration in natural language. You do not need to hunt through docs for the exact key or hand-edit JSON by yourself.

```text
/zed-config turn on autosave
/zed-config -g enable format on save
/zed-config bind ctrl+shift+c to new Agent thread
/zed-config add a Python debug config for this project
/zed-config recommend some good global settings
/zed-config look at this project and suggest settings
```

---

## 1. What It Does

`/zed-config` routes a natural-language request to the correct Zed config file and applies a **minimal patch** while preserving existing JSONC comments and unrelated fields.

| You say | Target file | Example |
|---|---|---|
| "autosave", "font size", "theme", "LSP" | `settings.json` | turn on autosave → `"autosave": "on_focus_change"` |
| "debug this Python file", "launch", "attach" | `debug.json` | appends a `Debugpy` launch profile |
| "bind / unbind / rebind a shortcut" | `keymap.json` | inserts `"ctrl-shift-c": "agent::NewThread"` |
| "run / build / test command" | `tasks.json` | appends a `cargo build` task |

Key features:

- **Two scopes**: global (user-level, such as `~/.config/zed/settings.json`) or project-level (`.zed/settings.json`, etc.). `-g` skips the prompt and forces global; without `-g`, if the target supports both scopes, the agent must first ask a chat-style two-option scope question.
- **Whitelist first, official docs as fallback**: 194 settings fields, 518 keymap actions, 4 DAP adapters, and 7 task templates are indexed locally. The skill only checks Zed's official docs when the request is ambiguous.
- **JSONC-safe edits**: string-level minimal edits only. Comments, trailing commas, and existing formatting are preserved.
- **Two recommendation modes**:
  - **Global recommendations** for new users: low-risk suggestions such as autosave, format on save, and relative line numbers, shown first and only written after confirmation.
  - **Project recommendations**: scans files like `package.json`, `tsconfig.json`, `pyproject.toml`, `Cargo.toml`, and `go.mod`, then suggests `.zed/` changes based on matched stack rules.
- **Zero runtime dependencies**: the agent only needs Read / Edit / Grep / Glob / WebFetch. No Python, Node, or jq is required.

---

## 2. Install

### Step 1: get the repository locally

Use either method:

```bash
git clone https://github.com/Zyl0812/smart-zed-config-skill
```

or download the ZIP and extract it.

### Step 2: place it under your host's `skills` directory

Common locations:

- **Codex**: `~/.codex/skills/zed-config`
- **Claude Code**: `~/.claude/skills/zed-config`

So the final layout should look like:

```text
~/.codex/skills/zed-config/
  SKILL.md
  references/
```

or:

```text
~/.claude/skills/zed-config/
  SKILL.md
  references/
```

### Step 3: reload the agent host

- If your host supports "reload skills" or a similar action, run it once
- Otherwise, restart the client

### Step 4: verify it works

Try a plain-language invocation:

```text
Use the zed-config skill to turn on autosave
```

If your host also recognizes pseudo-command style prompts, you can try:

```text
/zed-config turn on autosave
```

Notes:

- This repository does **not** require Python, Node, or jq
- Whether `/zed-config` is recognized as a slash-style command depends on the host; not every client treats it as a real command
- Even without slash-command support, natural-language matching against `SKILL.md` is enough for the skill to work

---

## 3. Usage Examples

After installation, all of the following styles can work:

```text
# Natural language (matched through the description in SKILL.md)
> Can you turn on Zed autosave?

# Pseudo-command style
> /zed-config turn on autosave

# Explicit invocation
> Use the zed-config skill to bind ctrl+shift+c to new Agent thread
```

### Example 1: change a single setting

```text
> /zed-config turn on autosave

Please choose where to apply the change:
  1. Global config
  2. This project

Please reply with 1 or 2 only.

> 1

✓ Edited ~/.config/zed/settings.json
  - autosave: "off" → "on_focus_change"
No restart required.
```

### Example 2: project-aware recommendations

```text
> /zed-config look at this project and suggest settings

Detected: TypeScript + Tailwind CSS + Prettier

Suggested writes to .zed/settings.json:
  • set TS/TSX/JS formatter to prettier and enable format_on_save
  • append tailwindcss-language-server to HTML/TSX language_servers

Apply all? [y/n]
```

### Example 3: beginner global recommendations

```text
> /zed-config -g recommend some good global settings

Recommended 7 low-risk settings:
  • autosave on focus change
  • format on save
  • relative line numbers
  • enable code ligatures
  • confirm before quit
  • wrap guide at 100
  • trim trailing whitespace and ensure final newline on save

Apply all / pick some / cancel?
```

---

## Safety Rails

The skill will refuse to:

- invent a Zed field that does not exist in the whitelist or official docs
- write a shortcut into `settings.json`, or a task into `debug.json` (routing errors)
- continue writing before scope selection is confirmed
- keep broken JSON after validation failure; it must roll back
- batch-write recommendations without your confirmation

---

## License

See the repository root.
