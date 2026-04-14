"""validate_json: 语法级校验 Zed 配置。

- JSON 语法是否合法（Zed 接受 JSONC；需兼容注释 / 末尾逗号）
- 最外层是否为 object
"""

from __future__ import annotations


def validate_json(text: str) -> tuple[bool, str | None]:
    raise NotImplementedError
