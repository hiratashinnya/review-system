"""鍵の完全一致と、SHA-256 の形の検査。"""

import re


def exact_object(value: object, fields: set[str]) -> dict:
    if type(value) is not dict or set(value) != fields:
        raise ValueError("cohort_schema_invalid")
    return value


def checked_hash(value: object) -> str:
    if type(value) is not str or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ValueError("cohort_hash_invalid")
    return value
