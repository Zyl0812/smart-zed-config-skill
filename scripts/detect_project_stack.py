"""detect_project_stack: 扫描项目识别技术栈，供项目级推荐使用。

识别文件示例：
- package.json / tsconfig.json / tailwind.config.{js,ts}   → ts, tailwind
- pyproject.toml / requirements.txt                       → python
- Cargo.toml                                              → rust
- go.mod                                                  → go

返回标签集合，用于在 recommendation-rules.project 中匹配。
"""

from __future__ import annotations


def detect_stack(project_root: str) -> set[str]:
    raise NotImplementedError
