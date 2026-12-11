"""書込前の ADR 参照整合性。"""
from dsv2.query import deps
from harness_trace import adapt_document
from pathlib import Path
from feedback_ledger.operational_storage import operational_storage
from feedback_ledger.paths_guard import FeedbackPathError
from feedback_ledger.relocated_assets import resolve_asset
from .index import index
from .schema import ADR_SPEC


def validate_assets(data, repo):
    try:
        with operational_storage(repo) as ledger_root:
            for asset in data["affected_assets"]:
                target = resolve_asset(asset, repo, ledger_root)
                if not target.exists():
                    raise ValueError(f"資産がrepo内に存在しない: {asset}")
    except FeedbackPathError as exc:
        raise ValueError(str(exc)) from exc


def validate_references(data, root, repo):
    meta = index(root, repo)
    meta["nodes"] = [node for node in meta["nodes"] if node["id"] != data["id"]]
    meta["nodes"].append(adapt_document(ADR_SPEC, data, "draft"))
    for edge in deps(meta, data["id"]):
        if not edge["exists"]:
            raise ValueError(f"参照が存在しない: {edge['to']}")
    if data["supersedes"] == data["id"]:
        raise ValueError("自分自身を supersedes できない")
    by_id = {node["id"]: node for node in meta["nodes"]}
    if any(edge["to"] == data["id"] for node in by_id.values()
           for edge in node["edges"] if edge.get("note") == "adr"):
        raise ValueError("supersedes が循環しうる既存参照")
