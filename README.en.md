# smart-zed-config

> [中文（主页）](./README.md) · **English**

The primary README for this repository is maintained in Chinese.

If you want the latest installation, usage, and behavior details, read the Chinese homepage:

- [README.md](./README.md)

If you are integrating or maintaining the skill itself, these files are the most important:

- [SKILL.md](./SKILL.md)
- [references/](./references/)

What this skill does, in one sentence:

- It lets an agent modify Zed `settings.json`, `debug.json`, `keymap.json`, and `tasks.json` from natural-language requests, with whitelist-first routing and JSONC-safe edits.

Examples:

```text
/zed-config turn on autosave
/zed-config -g enable format on save
/zed-config bind ctrl+shift+c to new Agent thread
/zed-config look at this project and suggest settings
```

For full documentation, use the Chinese README:

- [Go to README.md](./README.md)
