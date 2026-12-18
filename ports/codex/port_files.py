"""File fingerprints, JSON and path validation shared by the port commands."""

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import tempfile
import unicodedata


NAME = r"[a-z0-9]+(?:-[a-z0-9]+)*"
DIGEST = r"[0-9a-f]{64}"


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_json(path):
    try:
        return json.loads(path.read_bytes(), object_pairs_hook=unique_object)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def json_bytes(value, *, pretty=False):
    return json.dumps(value, ensure_ascii=True, sort_keys=True,
                      indent=2 if pretty else None,
                      separators=None if pretty else (",", ":")).encode("ascii")


def write_json(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        stage = Path(temp.name)
    try:
        stage.write_bytes(json_bytes(value, pretty=True) + b"\n")
        stage.chmod(0o644)
        stage.replace(path)
    finally:
        stage.unlink(missing_ok=True)


def safe_path(value):
    if (not isinstance(value, str) or not value or "\\" in value
            or any(ord(char) < 32 for char in value)
            or any(part in {"", ".", ".."} for part in value.split("/"))):
        raise ValueError(f"unsafe relative path: {value!r}")
    return PurePosixPath(value)


def checked_file(root, relative):
    path = root
    for part in safe_path(relative).parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f"symlink in source path: {relative}")
    if not path.is_file():
        raise ValueError(f"missing or non-regular source file: {relative}")
    return path


@dataclass(frozen=True)
class File:
    data: bytes
    executable: int

    @classmethod
    def read(cls, path):
        return cls(path.read_bytes(), stat.S_IMODE(path.stat().st_mode) & 0o111)

    def write(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(self.data)
        path.chmod(0o644 | self.executable)

    def fingerprint(self):
        return [hashlib.sha256(self.data).hexdigest(), self.executable]


def tree_digest(files):
    records = [[path, *files[path].fingerprint()] for path in sorted(files)]
    return hashlib.sha256(json_bytes(records)).hexdigest()


def validate_paths(paths):
    """Catch file/directory conflicts and aliases on case-insensitive filesystems."""
    seen = {}
    for path in paths:
        relative = safe_path(path)
        for item in [*relative.parents, relative]:
            spelling = item.as_posix()
            key = unicodedata.normalize("NFC", spelling).casefold()
            kind = item == relative
            if key in seen and seen[key] != (spelling, kind):
                raise ValueError(f"output path collision: {seen[key][0]} and {spelling}")
            seen[key] = (spelling, kind)
