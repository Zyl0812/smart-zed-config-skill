"""apply_patch: 对 Zed 配置文件打最小 JSON patch。

约定：
- 读原文件 → 备份 → 深合并 patch → 写回
- 只改指定字段；不重排、不覆盖无关内容
- 目标路径不存在则按层级创建；类型冲突则中止并报错
- 写入前由 validate_json + validate_semantics 校验
"""

from __future__ import annotations


def apply_patch(file_path: str, patch: dict) -> dict:
    raise NotImplementedError
