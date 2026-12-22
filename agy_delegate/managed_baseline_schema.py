"""baseline の記録の形（protocol 1 の5鍵と、project・shared 層ごとの exists・sha256）を検査する。

鍵の完全一致と SHA-256 の形の検査は cohort_validation を使う。protocol の版は cohort の proof とは別に数える。
"""

from .cohort_validation import checked_hash, exact_object

PROTOCOL = 1
RECORD_KEYS = {"protocol", "recorded_utc", "global_other_sha256", "project", "shared"}
LAYERS = ("project", "shared")
LAYER_KEYS = {"exists", "sha256"}
MALFORMED = "settings_baseline_malformed"


def checked_baseline(value: object) -> dict:
    """形が違えば ValueError。recorded_utc は鍵の有無だけを見る（照合に使わない）。"""
    record = exact_object(value, RECORD_KEYS)
    if type(record["protocol"]) is not int or record["protocol"] != PROTOCOL:
        raise ValueError(MALFORMED)
    checked_hash(record["global_other_sha256"])
    for layer in LAYERS:
        _check_layer(record[layer])
    return record


def _check_layer(value: object) -> None:
    """exists は真偽値で、実在なら sha256 は64桁の小文字16進、不在なら null。"""
    entry = exact_object(value, LAYER_KEYS)
    if entry["exists"] is True:
        checked_hash(entry["sha256"])
    elif entry["exists"] is not False or entry["sha256"] is not None:
        raise ValueError(MALFORMED)
