import os
import tempfile
from pathlib import Path

import pytest


def test_import_server():
    from src.server import mcp, _resolve_and_validate, _get_allowed_paths
    assert mcp is not None
    assert callable(_resolve_and_validate)
    assert callable(_get_allowed_paths)


def test_tools_registered():
    import asyncio
    from src.server import mcp
    tools = asyncio.run(mcp.list_tools())
    tool_names = {t.name for t in tools}
    expected = {
        "list_files", "read_file", "write_file", "create_folder",
        "search_files", "move_file", "copy_file", "get_file_info",
    }
    assert tool_names == expected, f"Missing tools: {expected - tool_names}"


@pytest.fixture
def temp_workspace():
    with tempfile.TemporaryDirectory() as td:
        old_environ = os.environ.get("ALLOWED_PATHS")
        os.environ["ALLOWED_PATHS"] = td
        old_cwd = Path.cwd()
        os.chdir(td)
        yield Path(td)
        os.chdir(old_cwd)
        if old_environ is not None:
            os.environ["ALLOWED_PATHS"] = old_environ
        else:
            del os.environ["ALLOWED_PATHS"]


def test_resolve_accepts_valid_path(temp_workspace):
    from src.server import _resolve_and_validate
    sub = temp_workspace / "subdir"
    sub.mkdir()
    result = _resolve_and_validate("subdir")
    assert result == sub.resolve()


def test_resolve_rejects_dot_dot(temp_workspace):
    from src.server import _resolve_and_validate
    with pytest.raises((ValueError, PermissionError)):
        _resolve_and_validate("../etc")


def test_resolve_rejects_absolute_outside(temp_workspace):
    from src.server import _resolve_and_validate
    with pytest.raises(PermissionError, match="Access denied"):
        _resolve_and_validate("C:\\Windows" if os.name == "nt" else "/etc")


def test_list_files_returns_entries(temp_workspace):
    from src.server import list_files
    (temp_workspace / "hello.txt").write_text("hello")
    (temp_workspace / "sub").mkdir()
    entries = list_files(".")
    names = {e["name"] for e in entries}
    assert "hello.txt" in names
    assert "sub" in names


def test_read_file_returns_content(temp_workspace):
    from src.server import read_file
    (temp_workspace / "test.txt").write_text("hello world")
    assert read_file("test.txt") == "hello world"


def test_read_file_nonexistent_raises(temp_workspace):
    from src.server import read_file
    with pytest.raises(FileNotFoundError):
        read_file("nonexistent.txt")


def test_write_file_overwrite(temp_workspace):
    from src.server import write_file
    (temp_workspace / "f.txt").write_text("old")
    write_file("f.txt", "new", mode="overwrite")
    assert (temp_workspace / "f.txt").read_text() == "new"


def test_write_file_append(temp_workspace):
    from src.server import write_file
    (temp_workspace / "f.txt").write_text("hello ")
    write_file("f.txt", "world", mode="append")
    assert (temp_workspace / "f.txt").read_text() == "hello world"


def test_write_file_create_new(temp_workspace):
    from src.server import write_file
    write_file("new.txt", "fresh", mode="create")
    assert (temp_workspace / "new.txt").read_text() == "fresh"


def test_write_file_create_existing_raises(temp_workspace):
    from src.server import write_file
    (temp_workspace / "f.txt").write_text("existing")
    with pytest.raises(FileExistsError):
        write_file("f.txt", "data", mode="create")


def test_create_folder(temp_workspace):
    from src.server import create_folder
    create_folder("a/b/c")
    assert (temp_workspace / "a" / "b" / "c").is_dir()


def test_search_files(temp_workspace):
    from src.server import search_files
    (temp_workspace / "foo.txt").write_text("")
    (temp_workspace / "bar.py").write_text("")
    (temp_workspace / "sub").mkdir()
    (temp_workspace / "sub" / "baz.txt").write_text("")
    matches = search_files("*.txt", ".")
    assert "foo.txt" in matches
    assert any(m.endswith("baz.txt") for m in matches)
    assert not any(m.endswith("bar.py") for m in matches)


def test_move_file(temp_workspace):
    from src.server import move_file
    (temp_workspace / "src.txt").write_text("move me")
    move_file("src.txt", "dst.txt")
    assert not (temp_workspace / "src.txt").exists()
    assert (temp_workspace / "dst.txt").read_text() == "move me"


def test_copy_file(temp_workspace):
    from src.server import copy_file
    (temp_workspace / "src.txt").write_text("copy me")
    copy_file("src.txt", "cpy.txt")
    assert (temp_workspace / "src.txt").read_text() == "copy me"
    assert (temp_workspace / "cpy.txt").read_text() == "copy me"


def test_get_file_info(temp_workspace):
    from src.server import get_file_info
    (temp_workspace / "info.txt").write_text("metadata")
    info = get_file_info("info.txt")
    assert info["type"] == "file"
    assert info["size"] == 8
    assert "modified" in info
    assert "created" in info
    assert "permissions" in info
