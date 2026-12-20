"""permissions の形が違う global（欠落・空・object でない・群が list でない・余分な allow）を bytes で返す（試験の支援）。

write_managed_permissions は現在の分類に依らず permissions だけを置き換え、baseline は permissions を除いて比べる。
そのため、これらの global を書込・記録・照合が同じに扱うことを確かめるのに使う（UT-TD-607-managed の J13・J33）。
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
    documents |= {f"{group}-{value!r}": settings_bytes(global_document(changed))
                  for (group, value), changed, _ in malformed_group_cases(form)}
    for extra, _ in [*other_allow_operations(native), *additional_file_targets(native)]:
        documents[extra] = settings_bytes(global_document(form | {"allow": [*form["allow"], extra]}))
    return documents
