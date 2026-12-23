"""lock の取得の試行の記録（Result の lock_attempts）。試行のたびに1要素を足す。"""


def started_attempt(attempts: list | None, lock: str, *, blocking: bool) -> dict[str, str | bool]:
    """試行の直前に呼ぶ。返す要素の acquired を、取れたときに呼出元が true にする。記録先が無ければ要素だけを返す。"""
    attempt = {"lock": lock, "blocking": blocking, "acquired": False}
    if attempts is not None:
        attempts.append(attempt)
    return attempt
