"""簡易 TOON 編碼工具，後續可替換為官方 toon 套件。"""

from __future__ import annotations

from typing import Dict, List


def toon_encode_list(rows: List[Dict], schema_name: str, columns: List[str]) -> str:
    """將一組 dict 列表用簡易 TOON 方式轉為字串。

    格式：
    # TOON:{schema_name} columns: col1,col2,col3
    value1 | value2 | value3
    """
    if not rows:
        return ""
    header = f"# TOON:{schema_name} columns: {','.join(columns)}"
    lines = [header]
    for row in rows:
        values = []
        for col in columns:
            value = row.get(col, "")
            if value is None:
                value = ""
            if isinstance(value, list):
                value = ",".join(map(str, value))
            values.append(str(value))
        lines.append(" | ".join(values))
    return "\n".join(lines)


def toon_encode_worldbook_entities(entities: List[Dict], schema_name: str = "world_entities") -> str:
    """針對 WorldbookEntityBrief 的列表進行 TOON 編碼。"""
    columns = ["id", "type", "name", "summary", "tags"]
    return toon_encode_list(entities, schema_name, columns)


# TODO: toon_decode 可在需要時補充
