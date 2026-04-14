# smart-zed-config

> **English** · [中文](./README.zh-CN.md)

A Claude Code / Codex skill that lets you edit [Zed](https://zed.dev) editor configuration in plain English (or Chinese). No more hunting through docs for the exact JSON key — just say what you want.

```text
/zed-config turn on autosave
/zed-config -g enable format on save
/zed-config bind ctrl+shift+c to new Agent thread
/zed-config add a Python debug config for this project
/zed-config recommend some good global settings
/zed-config look at this project and suggest settings
```

---

## 1. What it does

`/zed-config` routes a natural-language request to the right Zed config file and applies a **minimal patch** — preserving your JSONC comments and unrelated keys.

| You say | Target file | Example |
|---|---|---|
| "autosave", "font size", "theme", "LSP" | `settings.json` | turn on autosave → `"autosave": "on_focus_change"` |
| "debug this Python file" / "launch" / "attach" | `debug.json` | appends a `Debugpy` launch block |
| "bind / unbind / rebind a shortcut" | `keymap.json` | inserts `"ctrl-shift-c": "agent::NewThread"` |
| "run / build / test command" | `tasks.json` | appends a `cargo build` task |

Key properties:

- **Two scopes**: global (user-level, e.g. `~/.config/zed/settings.json`) or project (`.zed/settings.json` etc.). `-g` skips the prompt and forces global.
- **Whitelist first, internet as fallback**: 194 settings fields, 518 keymap actions, 4 DAP adapters, 7 task templates are indexed locally. Only when a request is uncertain does the skill hit Zed's official docs.
- **JSONC-safe edits**: modifications are string-level. Comments, trailing commas, and formatting are preserved.
- **Two recommendation modes**:
  - `global recommendation` for newcomers — outputs a curated list (autosave on focus change, format on save, relative line numbers, etc.) and waits for confirmation before writing.
  - `project recommendation` — scans `package.json` / `tsconfig.json` / `pyproject.toml` / `Cargo.toml` / `go.mod` etc., matches to stack-specific rules, and suggests writes into `.zed/`.
- **Zero runtime dependencies**: Claude uses Read / Edit / Grep / Glob / WebFetch. You do not need Python, Node, or jq installed.

---

## 2. Install

The skill lives under `~/.claude/skills/<name>/` on your machine. Pick one of:

### Option A — Copy (simple, manual updates)

```bash
cp -r /path/to/smart-zed-config "$HOME/.claude/skills/zed-config"
```

### Option B — Clone (easy to update via `git pull`)

```bash
git clone https://github.com/Zyl0812/smart-zed-config-skill "$HOME/.claude/skills/zed-config"
```

### Option C — Junction on Windows (tracks a local checkout)

```cmd
mklink /J "%USERPROFILE%\.claude\skills\zed-config" "D:\path\to\smart-zed-config"
```

Then restart Claude Code, or run `/reload-plugins`.

### Optional: expose as a real slash command

If you want `/zed-config ...` to be a first-class slash command (not just a natural-language trigger), create `~/.claude/commands/zed-config.md` with one line:

```markdown
Invoke the zed-config skill with this request: $ARGUMENTS
```

---

## 3. How to use

Once installed, any of these work:

```text
# Natural language (the skill's description matches)
> Can you turn on Zed's autosave?

# Pseudo-command (as documented)
> /zed-config turn on autosave

# Explicit invocation
> Use the zed-config skill to bind ctrl+shift+c to new Agent thread
```

### Worked example

```text
> /zed-config turn on autosave

Please choose the scope:
  1. Global config
  2. This project

> 1

✓ Edited ~/.config/zed/settings.json
  - autosave: "off" → "on_focus_change"
No restart required.
```

### Project-aware recommendations

```text
> /zed-config look at this project and suggest settings

Detected: TypeScript + Tailwind CSS + Prettier

Suggested writes to .zed/settings.json:
  • TS/TSX/JS formatter → prettier, format_on_save: on
  • HTML/TSX language_servers += tailwindcss-language-server

Apply all? [y/n]
```

### Global beginner pack

```text
> /zed-config -g recommend some good global settings

Recommendations (7 low-risk items):
  • autosave on focus change
  • format on save
  • relative line numbers
  • code ligatures on
  • confirm before quit
  • wrap guide at 100
  • trim trailing whitespace + final newline

Apply all / pick some / cancel?
```

---

## Safety rails

The skill will refuse to:

- invent a Zed field that doesn't exist in the whitelist or official docs
- write a shortcut into `settings.json`, or a task into `debug.json` (routing errors)
- keep a broken file around on validation failure — it rolls back
- batch-write recommendations without your confirmation

---

## Repository

- Source: <https://github.com/Zyl0812/smart-zed-config-skill>
- Agent runbook: [`SKILL.md`](./SKILL.md)
- Whitelists: [`references/`](./references/)

---

## License

See repository.
