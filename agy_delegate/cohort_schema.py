"""Windows helper の応答のうち、設定の3層の snapshot の厳密な検査。"""

from .cohort_fields import FILE_FIELDS
from .cohort_validation import checked_hash, exact_object


def validated_files(value: object) -> dict:
    """存在と不存在を区別した3つの snapshot 形式だけを受理する。"""
    files = exact_object(value, {"global", "project", "shared"})
    for key, value in files.items():
        entry = exact_object(value, FILE_FIELDS)
        if type(entry["exists"]) is not bool or (key == "global" and not entry["exists"]):
            raise ValueError("cohort_file_presence_invalid")
        for field in FILE_FIELDS - {"exists"}:
            if entry["exists"]:
                checked_hash(entry[field])
            elif entry[field] is not None:
                raise ValueError("cohort_absent_file_metadata_invalid")
    return files
