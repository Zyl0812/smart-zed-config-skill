"""validate_semantics: 按白名单做语义校验。

- settings: 字段存在于 zed-settings-map；值类型与枚举合法
- debug:    adapter 合法；request ∈ {launch, attach}；最小必填齐全
- keymap:   action 存在于 zed-keymap-map；绑定结构合法
- tasks:    任务对象结构合法（label / command 必填）
"""

from __future__ import annotations


def validate_semantics(kind: str, data: dict) -> tuple[bool, list[str]]:
    raise NotImplementedError
