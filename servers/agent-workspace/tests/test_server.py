import importlib
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))


class TestImports:
    def test_mcp_importable(self):
        import mcp  # noqa: F401

    def test_pydantic_importable(self):
        import pydantic  # noqa: F401

    def test_server_module_importable(self):
        import importlib
        mod = importlib.import_module("server")
        assert mod is not None


class TestToolRegistration:
    @pytest.fixture
    def server_mod(self):
        import importlib
        return importlib.import_module("server")

    def test_server_is_instance(self, server_mod):
        assert hasattr(server_mod, "server")
        assert server_mod.server is not None

    def test_tool_definitions_present(self, server_mod):
        tools = list(server_mod.server._tool_manager.list_tools())
        tool_names = {t.name for t in tools}
        expected_tools = {
            "create_task_file",
            "update_task_status",
            "create_agent_note",
            "read_agent_notes",
            "write_handoff",
            "list_active_projects",
            "save_research",
            "save_build_report",
            "save_debug_report",
        }
        assert expected_tools.issubset(tool_names), f"Missing tools: {expected_tools - tool_names}"


class TestPathValidation:
    def test_safe_resolve_allows_workspace(self, monkeypatch):
        from server import _safe_resolve, WORKSPACE_PATH
        p = WORKSPACE_PATH / "agent-outputs" / "test-agent" / "notes"
        resolved = _safe_resolve(p)
        assert resolved == p.resolve()

    def test_safe_resolve_rejects_traversal(self):
        from server import _safe_resolve
        bad_path = Path(tempfile.gettempdir()) / "outside.txt"
        with pytest.raises(PermissionError, match="Path traversal blocked"):
            _safe_resolve(bad_path)


class TestTools:
    @pytest.fixture(autouse=True)
    def setup(self, monkeypatch):
        self.tmpdir = Path(tempfile.mkdtemp())
        monkeypatch.setattr("server.WORKSPACE_PATH", self.tmpdir)

    def test_create_and_update_task(self):
        from server import create_task_file, update_task_status
        from server import CreateTaskFileInput, UpdateTaskStatusInput

        result = create_task_file(
            CreateTaskFileInput(
                agent_id="test-agent",
                task_title="Test Task",
                task_description="A test task",
                project="test-proj",
                priority="high",
            )
        )
        assert "Task file created" in result
        task_path = result.split(": ", 1)[1]

        result2 = update_task_status(
            UpdateTaskStatusInput(
                task_path=task_path,
                new_status="completed",
                notes="All done",
            )
        )
        assert "Task updated to completed" in result2

        content = Path(task_path).read_text(encoding="utf-8")
        assert "Test Task" in content
        assert "completed" in content
        assert "All done" in content

    def test_agent_notes(self):
        from server import create_agent_note, read_agent_notes
        from server import CreateAgentNoteInput, ReadAgentNotesInput

        create_agent_note(
            CreateAgentNoteInput(
                agent_id="test-agent",
                title="Note One",
                content="This is a test note.",
            )
        )
        create_agent_note(
            CreateAgentNoteInput(
                agent_id="test-agent",
                title="Note Two",
                content="Another note.",
            )
        )

        result = read_agent_notes(ReadAgentNotesInput(agent_id="test-agent"))
        assert "Note One" in result
        assert "Note Two" in result

    def test_write_handoff(self):
        from server import write_handoff
        from server import WriteHandoffInput

        result = write_handoff(
            WriteHandoffInput(
                from_agent="agent-a",
                to_agent="agent-b",
                task_summary="Handing off task X.",
                status="completed",
                blockers="None",
                next_steps="Deploy.",
            )
        )
        assert "Handoff written" in result

    def test_list_active_projects(self):
        from server import list_active_projects

        (self.tmpdir / "projects" / "alpha").mkdir(parents=True, exist_ok=True)
        (self.tmpdir / "projects" / "beta").mkdir(parents=True, exist_ok=True)

        result = list_active_projects()
        assert "alpha" in result
        assert "beta" in result

    def test_save_research(self):
        from server import save_research
        from server import SaveResearchInput

        result = save_research(
            SaveResearchInput(
                title="AI Safety",
                source="arxiv.org/abs/1234",
                content="Research findings here.",
                tags=["safety", "alignment"],
            )
        )
        assert "Research saved" in result

    def test_save_build_report(self):
        from server import save_build_report
        from server import SaveBuildReportInput

        result = save_build_report(
            SaveBuildReportInput(
                project="my-app",
                component="auth",
                status="success",
                details="Build passed all checks.",
                files_changed=["src/auth.py", "tests/test_auth.py"],
            )
        )
        assert "Build report saved" in result

    def test_save_debug_report(self):
        from server import save_debug_report
        from server import SaveDebugReportInput

        result = save_debug_report(
            SaveDebugReportInput(
                project="my-app",
                issue="Segfault on startup",
                logs="ERROR: segmentation fault",
                environment="Linux x86_64",
                resolution="Fixed null pointer dereference.",
            )
        )
        assert "Debug report saved" in result
