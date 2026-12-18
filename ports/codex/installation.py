"""Publish whole trees atomically, with installation ownership stored in the tree."""

from contextlib import contextmanager
import ctypes
import errno
import fcntl
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile
import unicodedata

from port_files import DIGEST, NAME, File, load_json, safe_path, validate_paths, write_json


RECEIPT = ".pstack-codex-receipt.json"


def directory(path):
    if path.is_symlink() or not path.is_dir():
        raise ValueError(f"expected a real directory: {path}")


@contextmanager
def locked(path):
    fd = os.open(path, os.O_RDONLY | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError(f"invalid lock file: {path}")
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def publish(stage, destination):
    """Exchange sibling trees with one syscall, including the ownership receipt."""
    if not os.path.lexists(destination):
        stage.rename(destination)
        return
    directory(destination)
    libc = ctypes.CDLL(None, use_errno=True)
    source, target = os.fsencode(stage), os.fsencode(destination)
    if sys.platform == "darwin":
        result = libc.renameatx_np(-2, source, -2, target, 0x00000002)  # RENAME_SWAP
    elif sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        result = libc.renameat2(-100, source, -100, target, 0x00000002)  # RENAME_EXCHANGE
    else:
        raise ValueError("atomic tree replacement requires macOS or Linux with renameat2")
    if result != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), destination)


def read_receipt(skills):
    path = skills / RECEIPT
    if not os.path.lexists(path):
        return {}
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"invalid installation receipt: {path}")
    receipt = load_json(path)
    if (not isinstance(receipt, dict) or type(receipt.get("schemaVersion")) is not int
            or receipt["schemaVersion"] != 1 or not isinstance(receipt.get("files"), dict)):
        raise ValueError(f"invalid installation receipt: {path}")
    files = receipt["files"]
    validate_paths(files)
    for relative, fingerprint in files.items():
        parts = safe_path(relative).parts
        if (len(parts) < 2 or not re.fullmatch(NAME, parts[0])
                or not isinstance(fingerprint, list) or len(fingerprint) != 2
                or not isinstance(fingerprint[0], str) or not re.fullmatch(DIGEST, fingerprint[0])
                or type(fingerprint[1]) is not int or fingerprint[1] & ~0o111):
            raise ValueError(f"invalid installation receipt entry: {relative}")
    return files


def fingerprint(skills, relative):
    path = skills
    parts = Path(relative).parts
    for part in parts[:-1]:
        path = path / part
        if path.is_symlink() or not path.is_dir():
            return None
    path = path / parts[-1]
    if path.is_symlink() or not path.is_file():
        return None
    return File.read(path).fingerprint()


def remove_files(stage, paths):
    parents = set()
    for relative in paths:
        path = stage / relative
        path.unlink()
        parents.update(parent for parent in path.parents if stage in parent.parents)
    for parent in sorted(parents, key=lambda path: -len(path.parts)):
        try:
            parent.rmdir()
        except OSError as exc:
            if exc.errno not in {errno.ENOTEMPTY, errno.EEXIST}:
                raise


def tree_state(path):
    """Detect edits to owned or unrelated entries while a new tree is staged."""
    if not path.exists():
        return {}
    return {item.relative_to(path): (info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns,
                                     info.st_ctime_ns)
            for root, dirs, files in os.walk(path, followlinks=False, onerror=raise_walk_error)
            for name in dirs + files
            for item in [Path(root) / name]
            for info in [item.lstat()]}


def raise_walk_error(error):
    raise error


@contextmanager
def edit_skills(skills):
    original = tree_state(skills)
    with tempfile.TemporaryDirectory(dir=skills.parent, prefix=".pstack-codex-") as temp:
        stage = Path(temp) / "skills"
        if skills.exists():
            shutil.copytree(skills, stage, symlinks=True)
        else:
            stage.mkdir(mode=0o755)
        yield stage
        if tree_state(skills) != original:
            raise ValueError(f"skills changed during staging: {skills}")
        publish(stage, skills)


def normalized(name):
    return unicodedata.normalize("NFC", name).casefold()


def preflight(skills, owned, desired):
    old_names = {path.split("/", 1)[0] for path in owned}
    new_names = {path.split("/", 1)[0] for path in desired}
    for path, expected in sorted(owned.items()):
        if fingerprint(skills, path) != expected:
            raise ValueError(f"locally modified or missing owned file: {path}")
    if skills.exists():
        for child in skills.iterdir():
            if normalized(child.name) in new_names and child.name not in old_names:
                raise ValueError(f"unrelated skill already exists: {child.name}")


def write_files(stage, owned, files):
    desired = {relative: file.fingerprint() for relative, file in files.items()}
    remove_files(stage, owned.keys() - desired.keys())
    for relative, file in sorted(files.items()):
        if owned.get(relative) == desired[relative]:
            continue
        target = stage
        parts = Path(relative).parts
        for index, part in enumerate(parts):
            if target.is_dir():
                for child in target.iterdir():
                    if normalized(child.name) == normalized(part) and child.name != part:
                        raise ValueError(f"output path collision: {relative} and {child.relative_to(stage)}")
            target = target / part
            if target.is_symlink() or (target.exists() and (
                    (index < len(parts) - 1 and not target.is_dir())
                    or (index == len(parts) - 1 and relative not in owned))):
                raise ValueError(f"unowned path blocks installation: {relative}")
        file.write(target)
    write_json(stage / RECEIPT, {"schemaVersion": 1, "files": desired})


@contextmanager
def project_skills(project, *, create):
    directory(project)
    agents = project / ".agents"
    if create:
        agents.mkdir(exist_ok=True)
    if not os.path.lexists(agents):
        yield None
        return
    directory(agents)
    with locked(agents / ".pstack-codex.lock"):
        skills = agents / "skills"
        if os.path.lexists(skills):
            directory(skills)
        yield skills


def install(project, rendered):
    files = {f"{name}/{path}": file for name, tree in rendered.items()
             for path, file in tree.items()}
    desired = {relative: file.fingerprint() for relative, file in files.items()}
    with project_skills(project, create=True) as skills:
        owned = read_receipt(skills)
        preflight(skills, owned, desired)
        if owned == desired:
            print("Installation is up to date.")
            return
        with edit_skills(skills) as stage:
            preflight(stage, owned, desired)
            write_files(stage, owned, files)
    print(f"Installed {len(rendered)} skills in {skills}.")


def uninstall(project):
    with project_skills(project, create=False) as skills:
        if skills is None or not os.path.lexists(skills / RECEIPT):
            print("No Codex port installation found.")
            return 0
        owned = read_receipt(skills)
        with edit_skills(skills) as stage:
            preserved = {path: expected for path, expected in owned.items()
                         if fingerprint(stage, path) != expected}
            remove_files(stage, owned.keys() - preserved.keys())
            if preserved:
                write_json(stage / RECEIPT, {"schemaVersion": 1, "files": preserved})
            else:
                (stage / RECEIPT).unlink()
    for path in sorted(preserved):
        print(f"preserved locally modified or missing file: {path}", file=sys.stderr)
    print(f"Removed {len(owned) - len(preserved)} owned files.")
    return int(bool(preserved))
