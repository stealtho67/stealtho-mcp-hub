import os
import tempfile
from pathlib import Path

import pytest


def test_import_server():
    import src.server
    assert src.server.mcp is not None
    assert callable(src.server._validate_project_path)
    assert callable(src.server.list_stealtho_projects)


def test_tools_registered():
    import asyncio
    from src.server import mcp

    tools = asyncio.run(mcp.list_tools())
    tool_names = {t.name for t in tools}
    expected = {
        "create_project_plan",
        "create_release_checklist",
        "inspect_project_structure",
        "generate_debug_report",
        "save_product_context",
        "list_stealtho_projects",
    }
    assert tool_names == expected, f"Missing tools: {expected - tool_names}"


@pytest.fixture
def fake_workspace():
    with tempfile.TemporaryDirectory() as td:
        old_ws = os.environ.get("WORKSPACE_ROOT")
        old_pd = os.environ.get("PROJECTS_DIR")
        old_rd = os.environ.get("REPORTS_DIR")
        old_cwd = Path.cwd()

        ws = Path(td)
        os.environ["WORKSPACE_ROOT"] = str(ws)
        os.environ["PROJECTS_DIR"] = str(ws / "projects")
        os.environ["REPORTS_DIR"] = str(ws / "reports")

        import src.server
        src.server.WORKSPACE_ROOT = Path(os.environ["WORKSPACE_ROOT"])
        src.server.PROJECTS_DIR = Path(os.environ["PROJECTS_DIR"])
        src.server.REPORTS_DIR = Path(os.environ["REPORTS_DIR"])

        (ws / "projects").mkdir(parents=True, exist_ok=True)

        os.chdir(td)
        yield ws
        os.chdir(old_cwd)

        if old_ws is not None:
            os.environ["WORKSPACE_ROOT"] = old_ws
        else:
            os.environ.pop("WORKSPACE_ROOT", None)
        if old_pd is not None:
            os.environ["PROJECTS_DIR"] = old_pd
        else:
            os.environ.pop("PROJECTS_DIR", None)
        if old_rd is not None:
            os.environ["REPORTS_DIR"] = old_rd
        else:
            os.environ.pop("REPORTS_DIR", None)

        import src.server
        src.server.WORKSPACE_ROOT = Path("/workspace")
        src.server.PROJECTS_DIR = src.server.WORKSPACE_ROOT / "projects"
        src.server.REPORTS_DIR = src.server.WORKSPACE_ROOT / "reports"


def test_validate_project_path_rejects_traversal():
    from src.server import _validate_project_path
    with pytest.raises(ValueError, match="Path traversal"):
        _validate_project_path("../etc")


def test_validate_project_path_rejects_slash():
    from src.server import _validate_project_path
    with pytest.raises(ValueError, match="single directory"):
        _validate_project_path("foo/bar")


def test_list_stealtho_projects_empty(tmp_path):
    import src.server
    src.server.PROJECTS_DIR = tmp_path / "projects"
    src.server.PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
    assert src.server.list_stealtho_projects() == []


def test_list_stealtho_projects_with_data(fake_workspace):
    from src.server import list_stealtho_projects
    proj = fake_workspace / "projects" / "myapp"
    proj.mkdir(parents=True, exist_ok=True)
    (proj / "plan.md").write_text("# Plan")
    (proj / "README.md").write_text("# Readme")

    result = list_stealtho_projects()
    assert len(result) >= 1
    entry = next(p for p in result if p["name"] == "myapp")
    assert entry["has_plan"] is True
    assert entry["has_readme"] is True
    assert "last_modified" in entry


def test_create_project_plan_creates_file(fake_workspace):
    from src.server import create_project_plan
    result = create_project_plan(
        project_name="testproj",
        title="Test Project",
        goals=["Goal 1", "Goal 2"],
        milestones=[
            {"name": "Alpha", "description": "First release", "deadline": "2026-06-01"},
        ],
        risks=["Risk 1"],
    )
    plan_path = fake_workspace / "projects" / "testproj" / "plan.md"
    assert plan_path.exists()
    content = plan_path.read_text(encoding="utf-8")
    assert "# Test Project" in content
    assert "Goal 1" in content
    assert "Alpha" in content
    assert "Risk 1" in content
    assert result.startswith("Project plan created")


def test_create_release_checklist_creates_file(fake_workspace):
    from src.server import create_release_checklist
    result = create_release_checklist(
        project_name="testproj",
        version="1.0.0",
        items=[
            {"task": "Run tests", "owner": "alice", "required": True},
            {"task": "Update docs", "owner": "bob", "required": False},
        ],
    )
    checklist_path = fake_workspace / "projects" / "testproj" / "release-checklist-v1.0.0.md"
    assert checklist_path.exists()
    content = checklist_path.read_text(encoding="utf-8")
    assert "[REQUIRED]" in content
    assert "Run tests" in content
    assert "Update docs" in content
    assert result.startswith("Release checklist created")


def test_inspect_project_structure_returns_tree(fake_workspace):
    from src.server import inspect_project_structure
    proj = fake_workspace / "projects" / "structproj"
    proj.mkdir(parents=True, exist_ok=True)
    (proj / "file_a.txt").write_text("a")
    (proj / "sub").mkdir()
    (proj / "sub" / "nested.md").write_text("nested")

    tree = inspect_project_structure("structproj")
    assert "structproj" in tree
    assert "file_a.txt" in tree
    assert "sub/" in tree
    assert "nested.md" in tree


def test_inspect_project_structure_nonexistent_raises(fake_workspace):
    from src.server import inspect_project_structure
    with pytest.raises(FileNotFoundError):
        inspect_project_structure("nonexistent")


def test_generate_debug_report_creates_file(fake_workspace):
    from src.server import generate_debug_report
    result = generate_debug_report(
        project_name="testproj",
        issue_title="Login crash",
        description="App crashes on login",
        steps_to_reproduce=["Open app", "Enter credentials", "Press login"],
        environment_info={"OS": "Windows", "Version": "11"},
        logs=["ERROR: crash at login.py:42"],
    )
    reports_dir = fake_workspace / "reports"
    files = list(reports_dir.glob("debug-testproj-*.md"))
    assert len(files) == 1
    content = files[0].read_text(encoding="utf-8")
    assert "# Debug Report: Login crash" in content
    assert "Enter credentials" in content
    assert "ERROR: crash" in content
    assert result.startswith("Debug report created")


def test_save_product_context_creates_file(fake_workspace):
    from src.server import save_product_context
    result = save_product_context(
        project_name="testproj",
        context_type="architecture",
        content="The system uses a microservices architecture.",
    )
    ctx_dir = fake_workspace / "projects" / "testproj" / "context"
    files = list(ctx_dir.glob("architecture-*.md"))
    assert len(files) == 1
    content = files[0].read_text(encoding="utf-8")
    assert "Architecture" in content
    assert "microservices" in content
    assert result.startswith("Product context saved")


def test_save_product_context_invalid_type(fake_workspace):
    from src.server import save_product_context
    with pytest.raises(ValueError, match="Invalid context_type"):
        save_product_context("testproj", "invalid_type", "content")


def test_list_stealtho_projects_shows_plans_and_readmes(fake_workspace):
    from src.server import list_stealtho_projects
    proj_a = fake_workspace / "projects" / "alpha"
    proj_a.mkdir(parents=True, exist_ok=True)
    (proj_a / "plan.md").write_text("")
    proj_b = fake_workspace / "projects" / "beta"
    proj_b.mkdir(parents=True, exist_ok=True)
    (proj_b / "README.md").write_text("")

    projects = {p["name"]: p for p in list_stealtho_projects()}
    assert projects["alpha"]["has_plan"] is True
    assert projects["alpha"]["has_readme"] is False
    assert projects["beta"]["has_plan"] is False
    assert projects["beta"]["has_readme"] is True
