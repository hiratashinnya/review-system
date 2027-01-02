"""permissions の欠落・空（全群が空を含む）・非 object・非 list の群・文字列でない要素・余分な allow を持つ global を作る（試験の支援）。

write_managed_permissions は現在の分類に依らず permissions だけを置き換え、baseline は permissions を除いて比べる。
書込・記録・照合がこれらを受け付ける確認（19d・24g、UT-TD の J13・J33）と、読み直しで不一致になる確認（22a）に使う。
permissions 以外のメンバは global_document と同じ。
"""

from tests.agy_delegate.permission_reason_cases import (absent_or_empty_permissions, additional_file_targets,
                                                        malformed_group_cases, nonobject_permissions_documents,
                                                        other_allow_operations)
from tests.agy_delegate.settings_fixtures import global_document, settings_bytes


def permissions_shape_documents(form: dict, native: str) -> dict[str, bytes]:
    """form は群の揃った permissions、native は余分な allow の引数に使う native 表記。"""
    documents = {name: settings_bytes(document) for name, document, _ in absent_or_empty_permissions()}
    documents |= nonobject_permissions_documents()
    documents |= {name: settings_bytes(global_document(changed)) for name, changed, _ in malformed_group_cases(form)}
    for extra, _ in [*other_allow_operations(native), *additional_file_targets(native)]:
        documents[extra] = settings_bytes(global_document(form | {"allow": [*form["allow"], extra]}))
    return documents
