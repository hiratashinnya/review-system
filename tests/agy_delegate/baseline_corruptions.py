"""25b の入力。正常に記録した baseline の鍵・値・JSON 表記を一箇所ずつ変える。

層（project・shared）の違反は、実在の層（sha256 は64桁）と不在の層（sha256 は null）の両方に入れる。
exists を真偽値・`is True`・`== True`・"true"/"false" のどの読み方で読む実装でも、どちらか一方の状態では
違反した欄だけが正しい記録と違う入力になる（UT-TD-607-managed 4b の (G)）。
"""

import json

from tests.agy_delegate.baseline_case import KEYS
from tests.agy_delegate.settings_fixtures import settings_bytes

LAYER_KEYS = ("exists", "sha256")
LAYERS = ("project", "shared")
NON_OBJECTS = {"array": [], "string": "x", "number": 1, "boolean": True, "null": None}
BAD_DIGESTS = {"uppercase": "A" * 64, "63-digits": "a" * 63, "65-digits": "a" * 65,
               "non-hex": "g" + "a" * 63, "trailing-newline": "a" * 64 + "\n", "empty-string": "",
               "array": [], "object": {}, "number": 1, "zero": 0, "boolean": True, "boolean-false": False, "null": None}
WRONG_EXISTS = {"array": [], "object": {}, "null": None, "string-true": "true", "string-false": "false",
                "number-one": 1, "zero": 0}


def corrupt_baseline_cases(content):
    """両層が実在する記録の、最上位の欄と各層の違反。"""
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
        yield from layer_cases(content, layer, "")


def absent_layer_cases(absent, present):
    """両層が不在の記録の、各層の違反。不在の層に実在の層の SHA-256 を入れた食い違いも含む。"""
    for layer in LAYERS:
        yield from layer_cases(absent, layer, "-while-absent")
        entry = absent[layer] | {"sha256": present[layer]["sha256"]}
        yield f"{layer}-sha256-while-absent", absent | {layer: entry}


def layer_cases(content, layer, suffix):
    """content の layer の欄を一つずつ変える。null の sha256 は実在の層でだけ違反（不在の層では正しい値）。"""
    entry = content[layer]
    prefix = f'"{layer}": {{'.encode()
    duplicate = prefix + f'"exists": {json.dumps(entry["exists"])},'.encode()
    yield f"{layer}-duplicate-exists{suffix}", settings_bytes(content).replace(prefix, duplicate, 1)
    variants = [(f"not-object-{name}", value) for name, value in NON_OBJECTS.items()]
    variants += [(f"missing-{key}", {name: value for name, value in entry.items() if name != key}) for key in LAYER_KEYS]
    variants += [("extra-key", entry | {"extra": 1})]
    variants += [(f"exists-not-bool-{name}", entry | {"exists": value}) for name, value in WRONG_EXISTS.items()]
    for name, value in BAD_DIGESTS.items():
        if value is None and not entry["exists"]:
            continue
        variants.append(("sha256-null-while-present" if value is None else f"sha256-{name}", entry | {"sha256": value}))
    for name, value in variants:
        yield f"{layer}-{name}{suffix}", content | {layer: value}
