"""置換後の読み直しで観測する不一致（22a）。分類・切替の理由の fixture を共有する。"""

from tests.agy_delegate.classification_reason_inputs import reason_inputs
from tests.agy_delegate.global_settings_cases import invalid_global_cases
from tests.agy_delegate.permission_shape_cases import permissions_shape_documents
from tests.agy_delegate.settings_fixtures import expected_managed_form, global_document, native_root, settings_bytes


def mismatched_readback_documents(main, base, workspace, other, valid):
    """読めない global、形や規則の不一致、別の依頼元の完全な管理形。"""
    yield from invalid_global_cases(valid).items()
    shape_cases = permissions_shape_documents(valid["permissions"], native_root(workspace))
    yield from shape_cases.items()
    for case, requester in (("other-requester", other), ("absent-requester", base / "gone" / "wt-z")):
        permissions = expected_managed_form(native_root(requester))
        yield case, settings_bytes(global_document(permissions, model="置換後に観測した値"))
    for branch, cases in reason_inputs(main, base, workspace, other).items():
        for case, permissions, _ in cases:
            content = settings_bytes(global_document(permissions))
            if shape_cases.get(case) != content:
                yield (branch, case), content
