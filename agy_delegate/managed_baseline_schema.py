"""baseline の記録の形（protocol 1 の5鍵と、project・shared 層ごとの exists・sha256）を検査する。"""

import re

PROTOCOL = 1
RECORD_KEYS = frozenset({"protocol", "recorded_utc", "global_other_sha256", "project", "shared"})
LAYERS = ("project", "shared")
LAYER_KEYS = frozenset({"exists", "sha256"})
SHA256_HEX = re.compile(r"[0-9a-f]{64}")
MALFORMED = "settings_baseline_malformed"


def checked_baseline(record: object) -> dict:
    """形が違えば ValueError。recorded_utc は鍵の有無だけを見る（照合に使わない）。"""
    if type(record) is not dict or record.keys() != RECORD_KEYS:
        raise ValueError(MALFORMED)
    if type(record["protocol"]) is not int or record["protocol"] != PROTOCOL:
        raise ValueError(MALFORMED)
    if not _is_sha256(record["global_other_sha256"]):
        raise ValueError(MALFORMED)
    for layer in LAYERS:
        _check_layer(record[layer])
    return record


def _check_layer(entry: object) -> None:
    """exists は真偽値で、実在なら sha256 は64桁の小文字16進、不在なら null。"""
    if type(entry) is not dict or entry.keys() != LAYER_KEYS or type(entry["exists"]) is not bool:
        raise ValueError(MALFORMED)
    if not (_is_sha256(entry["sha256"]) if entry["exists"] else entry["sha256"] is None):
        raise ValueError(MALFORMED)


def _is_sha256(value: object) -> bool:
    return type(value) is str and SHA256_HEX.fullmatch(value) is not None
