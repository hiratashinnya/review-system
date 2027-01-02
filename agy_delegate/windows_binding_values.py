"""Windows読取専用応答をclosed schemaとして検査する。"""

from .cohort_schema import validated_files
from .cohort_validation import checked_hash, exact_object

REPLY_FIELDS = {"ok", "nonce", "windows_os_sha256", "windows_principal_sha256",
                "executable_sha256", "files", "admin_gateway_candidate_absent",
                "gateway_environment_present", "update_disabled_for_child", "os_cwd_observed",
                "settings_writes", "agy_launches", "agy_process_running"}


def validated_windows_reply(value: object, nonce: str) -> dict:
    """raw message/pathを返さず、nonceと値型・作用0を検査する。agy_process_running は型だけを見て、呼出元が判定する。"""
    try:
        reply = exact_object(value, REPLY_FIELDS)
        if reply["ok"] is not True or reply["nonce"] != nonce or type(reply["agy_process_running"]) is not bool:
            raise ValueError("cohort_windows_reply_invalid")
        for name in ("windows_os_sha256", "windows_principal_sha256", "executable_sha256"):
            checked_hash(reply[name])
        validated_files(reply["files"])
        for name, expected in (("admin_gateway_candidate_absent", True),
                               ("gateway_environment_present", False),
                               ("update_disabled_for_child", True), ("os_cwd_observed", False)):
            if type(reply[name]) is not bool or reply[name] is not expected:
                raise ValueError("cohort_windows_reply_invalid")
        if any(type(reply[name]) is not int or reply[name] != 0
               for name in ("settings_writes", "agy_launches")):
            raise ValueError("cohort_windows_reply_invalid")
    except (ValueError, KeyError, TypeError):
        raise ValueError("cohort_windows_reply_invalid") from None
    return reply
