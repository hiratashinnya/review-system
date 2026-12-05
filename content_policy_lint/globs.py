"""Case-sensitive, repository-relative path glob matching."""
from fnmatch import fnmatchcase


def path_matches(path: str, glob: str) -> bool:
    parts = path.split("/")
    positions = {0}
    for pattern in glob.split("/"):
        if pattern == "**":
            positions = set(range(min(positions), len(parts) + 1)) if positions else set()
        else:
            positions = {index + 1 for index in positions
                         if index < len(parts) and fnmatchcase(parts[index], pattern)}
    return len(parts) in positions
