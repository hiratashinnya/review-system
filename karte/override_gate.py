"""Issue #523: owner override の FBK 実在検証と verdict ゲート。

scope 原本の出所は #800/#797 の trusted 記録だけで判定する。
"""
from . import scope_ledger, scope_origin
from .errors import KarteUsageError


def _valid(store, reference):
    from feedback_ledger.schema import LEDGER_ID_RE

    return bool(LEDGER_ID_RE.fullmatch(reference) and store.by_id("ledger", reference))


def _load_store(root):
    from feedback_ledger.paths_guard import FeedbackPathError
    from feedback_ledger.store import load_store
    from feedback_ledger.operational_storage import operational_storage

    try:
        with operational_storage(root) as ledger_root:
            store = load_store(ledger_root)
            if any(finding.level == "ERROR" for finding in store.findings):
                raise KarteUsageError("feedback_ledger の検証に失敗")
            return store
    except FeedbackPathError as exc:
        raise KarteUsageError(f"feedback_ledger を検証できない: {exc}") from exc


def require_ref(root, reference):
    """書込み前に台帳の実在・ID 形式を確認（存在しなければ fail-close）。"""
    if not _valid(_load_store(root), reference):
        raise KarteUsageError(f"override_ref が実在する feedback_ledger entry を指さない: {reference}")


def invalid_refs(root, accepted):
    """ingest-review が台帳を書き始める前に拒否する参照一覧。"""
    refs = {entry.item.override_ref for entry in accepted if entry.item.override_ref}
    if not refs:
        return []
    store = _load_store(root)
    return [f"override_ref が実在する feedback_ledger entry を指さない: {ref}"
            for ref in sorted(refs) if not _valid(store, ref)]


def pending(karte, root):
    """finding ID → clean を妨げる理由（既存台帳の読み取りは緩和）。"""
    origins = scope_origin.first_writers(karte.issue, root)
    declared = scope_origin.reviewer_declarations(karte.issue, root)
    owner_scopes = scope_ledger.owner_scopes(karte.issue, root)
    open_items = karte.open_findings()
    refs = {item.override_ref for item in open_items if item.override_ref}
    store = _load_store(root) if refs else None
    result = {}
    for item in open_items:
        fid = item.id
        requires = item.disposition == "waived"
        if fid in owner_scopes:
            if fid in declared:
                requires |= any(scope != owner_scopes[fid] for _round, scope in declared[fid])
            elif origins.get(fid) == "main":
                # 待機取消後の旧 ingest-review は reviewer 原本を証明できない。
                # オーナーが scope を確定したなら少なくとも決定記録を要求する。
                requires = True
            else:
                result[fid] = "owner scope に対応する検証済み reviewer 申告原本がない"
                continue
        if requires and not item.override_ref:
            result[fid] = "オーナー判断の override_ref が未記入"
        elif item.override_ref and not _valid(store, item.override_ref):
            result[fid] = "override_ref の参照先が不正または存在しない"
    return result
