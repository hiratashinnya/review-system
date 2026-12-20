"""25b の入力。正常に記録した baseline の鍵・値・JSON 表記を一箇所ずつ変える。"""

from tests.agy_delegate.baseline_case import KEYS
from tests.agy_delegate.settings_fixtures import settings_bytes

LAYER_KEYS = ("exists", "sha256")
LAYERS = ("project", "shared")
NON_OBJECTS = {"array": [], "string": "x", "number": 1, "boolean": True, "null": None}
BAD_DIGESTS = {"uppercase": "A" * 64, "63-digits": "a" * 63, "65-digits": "a" * 65,
               "non-hex": "g" + "a" * 63, "trailing-newline": "a" * 64 + "\n",
               **{key: value for key, value in NON_OBJECTS.items() if key != "string"}, "object": {}}


def corrupt_baseline_cases(content):
    raw = settings_bytes(content)
    yield "invalid-json", raw.rstrip()[:-1]
    yield "invalid-utf8", raw.replace(b'"recorded_utc": "', b'"recorded_utc": "\xff', 1)
    yield "overlarge", raw + b" " * (2 * 1024 * 1024)
    for name, value in NON_OBJECTS.items():
        yield f"baseline-not-object-{name}", value
    for key in sorted(KEYS):
        yield f"missing-{key}", {name: value for name, value in content.items() if name != key}
    yield "extra-baseline-key", content | {"extra": 1}
    yield "duplicate-protocol", b'{"protocol": 1,' + raw[1:]
    yield "unsupported-protocol", content | {"protocol": 2}
    for name, value in {**NON_OBJECTS, "object": {}, "string": "1", "number": 1.0}.items():
        yield f"protocol-not-integer-{name}", content | {"protocol": value}
    for name, value in BAD_DIGESTS.items():
        yield f"global_other_sha256-{name}", content | {"global_other_sha256": value}
    for layer in LAYERS:
        prefix = f'"{layer}": {{'.encode()
        yield f"{layer}-duplicate-exists", raw.replace(prefix, prefix + b'"exists": true,', 1)
        for name, entry in corrupt_layer_cases(content[layer]):
            yield f"{layer}-{name}", content | {layer: entry}


def corrupt_layer_cases(entry):
    for name, value in NON_OBJECTS.items():
        yield f"not-object-{name}", value
    for key in LAYER_KEYS:
        yield f"missing-{key}", {name: value for name, value in entry.items() if name != key}
    yield "extra-key", entry | {"extra": 1}
    wrong_types = {"array": [], "object": {}, "null": None, "string": "true", "number": 1, "zero": 0}
    for name, value in wrong_types.items():
        yield f"exists-not-bool-{name}", entry | {"exists": value}
    for name, value in BAD_DIGESTS.items():
        label = "null-while-present" if value is None else name
        yield f"sha256-{label}", entry | {"sha256": value}


def absent_layer_cases(absent, present):
    for layer in LAYERS:
        for key in LAYER_KEYS:
            entry = {name: value for name, value in absent[layer].items() if name != key}
            yield f"{layer}-missing-{key}-while-absent", absent | {layer: entry}
        entry = absent[layer] | {"sha256": present[layer]["sha256"]}
        yield f"{layer}-sha256-while-absent", absent | {layer: entry}
