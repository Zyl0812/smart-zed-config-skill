"""diff_summary: 生成人类可读的变更摘要。

输入 before / after 两个 JSON dict，输出：
- 新增字段
- 修改字段（旧值 → 新值）
- 删除字段
用于向用户展示最小修改内容。
"""

from __future__ import annotations


def diff_summary(before: dict, after: dict) -> str:
    raise NotImplementedError
