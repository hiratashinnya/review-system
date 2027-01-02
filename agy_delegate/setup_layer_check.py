"""project・shared の層が、自分の許可を持たないことを確かめる。確かめた bytes そのものから、baseline の指紋を作る。"""

from pathlib import Path

from .managed_classification import RULE_GROUPS
from .managed_settings_document import settings_object
from .managed_settings_fingerprints import layer_content, layer_content_fingerprint

PERMISSION_MEMBERS = frozenset(("permissions", *RULE_GROUPS))


def checked_layer(layer: str, path: Path) -> dict:
    """層の指紋。許可を持つか、JSON object として読めなければ、その層の理由の ValueError。層が無いのは正しい。"""
    try:
        content = layer_content(path)
        permitted = content is not None and holds_permissions(settings_object(content))
    except ValueError:
        raise ValueError(f"settings_{layer}_layer_unreadable_or_invalid") from None
    if permitted:
        raise ValueError(f"settings_{layer}_permissions_present")
    return layer_content_fingerprint(content)


def holds_permissions(document: dict) -> bool:
    """permissions・allow・ask・deny のメンバが、どの深さかで、object と array のほかの値を1つでも含むか。

    agy の画面は、許可を root の2段下に入れ、消した後に空の入れ物を残す（UT-TD-607-setup の R3）。
    """
    remaining: list[tuple[object, bool]] = [(document, False)]
    while remaining:
        value, within_permissions = remaining.pop()
        if isinstance(value, dict):
            remaining += [(member, within_permissions or name in PERMISSION_MEMBERS) for name, member in value.items()]
        elif isinstance(value, list):
            remaining += [(item, within_permissions) for item in value]
        elif within_permissions:
            return True
    return False
