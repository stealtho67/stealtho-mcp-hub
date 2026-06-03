import fnmatch
import logging
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from mcp.server.fastmcp import FastMCP

logger = logging.getLogger("filesystem-safe")


DEFAULT_ALLOWED_PATHS = [
    "/workspace/shared",
    "/workspace/incoming",
    "/workspace/exports",
    "/workspace/agent-outputs",
    "/workspace/projects",
]

MAX_FILE_SIZE = 1_048_576
BINARY_EXTENSIONS = frozenset({
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".webp",
    ".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar",
    ".exe", ".dll", ".so", ".dylib", ".bin", ".msi",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".mp3", ".mp4", ".avi", ".mov", ".mkv", ".wav", ".flac",
    ".pyc", ".pyo", ".pyd",
    ".ttf", ".otf", ".woff", ".woff2",
    ".db", ".sqlite", ".sqlite3",
})

mcp = FastMCP(
    "filesystem-safe",
    instructions="Controlled file system access for AI agents.",
)


def _get_allowed_paths() -> list[Path]:
    raw = os.environ.get("ALLOWED_PATHS")
    if raw:
        return [Path(p.strip()) for p in raw.split(os.pathsep) if p.strip()]
    return [Path(p) for p in DEFAULT_ALLOWED_PATHS]


def _resolve_and_validate(path_str: str) -> Path:
    normalized = path_str.replace("\\", "/")
    if ".." in normalized.split("/"):
        raise ValueError("Path traversal detected: '..' is not allowed")

    raw = Path(path_str)
    if raw.is_absolute():
        resolved = raw.resolve()
    else:
        resolved = Path.cwd() / raw
        resolved = resolved.resolve()

    allowed = _get_allowed_paths()
    for base in allowed:
        try:
            resolved.relative_to(base.resolve())
            return resolved
        except ValueError:
            continue

    raise PermissionError(
        f"Access denied: '{resolved}' is not within any approved mount point. "
        f"Allowed: {[str(p) for p in allowed]}"
    )


def _is_binary(path: Path) -> bool:
    return path.suffix.lower() in BINARY_EXTENSIONS


def _file_age_days(path: Path) -> float:
    now = time.time()
    mtime = path.stat().st_mtime
    return (now - mtime) / 86400


@mcp.tool()
def list_files(path: str) -> list[dict]:
    """List files and directories at the given path within approved mount points."""
    target = _resolve_and_validate(path)

    if not target.exists():
        raise FileNotFoundError(f"Path does not exist: '{target}'")
    if not target.is_dir():
        raise NotADirectoryError(f"Path is not a directory: '{target}'")

    entries = []
    for entry in sorted(target.iterdir()):
        try:
            stat = entry.stat()
            entries.append({
                "name": entry.name,
                "type": "dir" if entry.is_dir() else "file",
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
            })
        except OSError:
            continue

    return entries


@mcp.tool()
def read_file(path: str) -> str:
    """Read the content of a text file within approved mount points (max 1 MB)."""
    target = _resolve_and_validate(path)

    if not target.exists():
        raise FileNotFoundError(f"File does not exist: '{target}'")
    if not target.is_file():
        raise IsADirectoryError(f"Path is a directory, not a file: '{target}'")

    size = target.stat().st_size
    if size > MAX_FILE_SIZE:
        raise ValueError(
            f"File too large ({size} bytes). Maximum allowed: {MAX_FILE_SIZE} bytes"
        )

    if _is_binary(target):
        raise ValueError(
            f"Binary file detected: '{target.name}'. Use an appropriate tool for binary files."
        )

    try:
        return target.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise ValueError(
            f"File '{target.name}' does not appear to be a valid UTF-8 text file."
        )


@mcp.tool()
def write_file(
    path: str,
    content: str,
    mode: Literal["overwrite", "append", "create"] = "overwrite",
) -> str:
    """Write content to a file within approved mount points."""
    target = _resolve_and_validate(path)

    if mode == "create" and target.exists():
        raise FileExistsError(
            f"File already exists and mode is 'create': '{target}'"
        )

    if mode == "overwrite" and not target.exists():
        raise FileNotFoundError(
            f"Cannot overwrite: file does not exist: '{target}'"
        )

    if mode == "append" and not target.exists():
        raise FileNotFoundError(
            f"Cannot append: file does not exist: '{target}'"
        )

    target.parent.mkdir(parents=True, exist_ok=True)

    if mode == "append":
        with target.open("a", encoding="utf-8") as f:
            f.write(content)
    else:
        target.write_text(content, encoding="utf-8")

    return f"Successfully wrote {len(content.encode('utf-8'))} bytes to '{target}'"


@mcp.tool()
def create_folder(path: str) -> str:
    """Create a directory (and parents) within approved mount points."""
    target = _resolve_and_validate(path)

    if target.exists():
        if target.is_dir():
            return f"Directory already exists: '{target}'"
        raise FileExistsError(f"Path exists but is not a directory: '{target}'")

    target.mkdir(parents=True, exist_ok=True)
    return f"Created directory: '{target}'"


@mcp.tool()
def search_files(pattern: str, root_path: str) -> list[str]:
    """Search for files matching a glob pattern within approved mount points."""
    root = _resolve_and_validate(root_path)

    if not root.exists():
        raise FileNotFoundError(f"Root path does not exist: '{root}'")
    if not root.is_dir():
        raise NotADirectoryError(f"Root path is not a directory: '{root}'")

    matches = []
    for entry in root.rglob("*"):
        try:
            if entry.is_file() and fnmatch.fnmatch(entry.name, pattern):
                matches.append(str(entry.relative_to(root)))
        except OSError:
            continue

    return sorted(str(Path(m).as_posix()) for m in matches)


@mcp.tool()
def move_file(source: str, destination: str) -> str:
    """Move or rename a file within approved mount points."""
    src = _resolve_and_validate(source)
    dst = _resolve_and_validate(destination)

    if not src.exists():
        raise FileNotFoundError(f"Source does not exist: '{src}'")

    dst.parent.mkdir(parents=True, exist_ok=True)

    src.rename(dst)
    return f"Moved '{src}' -> '{dst}'"


@mcp.tool()
def copy_file(source: str, destination: str) -> str:
    """Copy a file within approved mount points."""
    src = _resolve_and_validate(source)
    dst = _resolve_and_validate(destination)

    if not src.exists():
        raise FileNotFoundError(f"Source does not exist: '{src}'")
    if not src.is_file():
        raise IsADirectoryError(f"Source is not a file: '{src}'")

    dst.parent.mkdir(parents=True, exist_ok=True)

    import shutil
    shutil.copy2(src, dst)
    return f"Copied '{src}' -> '{dst}'"


@mcp.tool()
def get_file_info(path: str) -> dict:
    """Get metadata for a file or directory within approved mount points."""
    target = _resolve_and_validate(path)

    if not target.exists():
        raise FileNotFoundError(f"Path does not exist: '{target}'")

    stat = target.stat()
    return {
        "size": stat.st_size,
        "type": "dir" if target.is_dir() else "file",
        "modified": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
        "created": datetime.fromtimestamp(stat.st_ctime, tz=timezone.utc).isoformat(),
        "permissions": oct(stat.st_mode & 0o777),
    }


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
