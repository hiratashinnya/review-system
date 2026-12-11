"""dispatch前に全artifactの参照・木・DAGとcommitされた参照実体を検査する。"""
from pathlib import Path
from feedback_ledger.operational_storage import operational_storage
from issue_envelope.check import check
from issue_envelope.query import index
from .committed_artifact import read_committed_artifact
from .external_ledger_snapshot import verify_ledger_snapshot


def verify_repository_artifacts(root: Path) -> dict[Path, str]:
    root = root.resolve()
    with operational_storage(root) as ledger:
        if ledger == root:
            return _verify(root)
        oid, documents = verify_ledger_snapshot(ledger)
        verified = _verify(root, documents)
        if verify_ledger_snapshot(ledger, oid)[1] != documents:
            raise ValueError("external ledger document collection changed")
        return verified


def _verify(root, external_documents=frozenset()):
    errors = check(root)
    if errors:
        raise ValueError("repository artifact validation: " + "; ".join(errors))
    nodes = index(root)["nodes"]
    verified, seen = {}, set()
    for node in nodes:
        path = Path(node["yaml_path"])
        if path in external_documents:
            seen.add(path)
            continue
        read_committed_artifact(path, root)
        verified[path.resolve()] = node["id"]
    if seen != external_documents:
        raise ValueError("external ledger index differs from committed collection")
    return verified
