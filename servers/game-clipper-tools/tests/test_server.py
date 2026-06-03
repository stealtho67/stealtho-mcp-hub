import json
import os
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.server import (
    server,
    _format_size,
    _datetime_str,
    TOOL_DEFINITIONS,
    _TOOL_HANDLERS,
    _inspect_video_file,
    _list_game_clipper_exports,
    _read_render_logs,
    _run_ffmpeg_probe,
    _run_release_check,
    _save_clip_pipeline_report,
    handle_list_tools,
)
import mcp.types as types


class TestHelpers:
    def test_format_size_bytes(self):
        assert _format_size(500) == "500 B"

    def test_format_size_kb(self):
        assert _format_size(2048) == "2.0 KB"

    def test_format_size_mb(self):
        assert _format_size(5 * 1024 * 1024) == "5.0 MB"

    def test_format_size_gb(self):
        assert _format_size(2 * 1024 ** 3) == "2.00 GB"

    def test_datetime_str(self):
        result = _datetime_str(0)
        assert "1970-01-01" in result


class TestToolRegistration:
    @pytest.mark.anyio
    async def test_list_tools(self):
        result = await handle_list_tools()
        tool_names = [t.name for t in result]
        assert "inspect_video_file" in tool_names
        assert "list_game_clipper_exports" in tool_names
        assert "read_render_logs" in tool_names
        assert "run_ffmpeg_probe" in tool_names
        assert "run_release_check" in tool_names
        assert "save_clip_pipeline_report" in tool_names
        assert len(tool_names) == 6

    def test_handler_registry(self):
        for tool in TOOL_DEFINITIONS:
            assert tool.name in _TOOL_HANDLERS, f"Missing handler for {tool.name}"


class TestInspectVideoFile:
    @pytest.mark.anyio
    async def test_file_not_found(self):
        result = await _inspect_video_file("/nonexistent/video.mp4")
        text = json.loads(result[0].text)
        assert text["exists"] is False
        assert text["filename"] == "video.mp4"
        assert text["size_mb"] == 0

    @pytest.mark.anyio
    async def test_file_exists(self):
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as f:
            f.write(b"\x00" * 1024 * 1024)
            tmp_path = f.name
        try:
            result = await _inspect_video_file(tmp_path)
            text = json.loads(result[0].text)
            assert text["exists"] is True
            assert text["extension"] == ".mp4"
            assert text["size_mb"] == 1.0
        finally:
            os.unlink(tmp_path)


class TestListGameClipperExports:
    @pytest.mark.anyio
    async def test_directory_not_found(self):
        result = await _list_game_clipper_exports("/nonexistent/exports")
        text = json.loads(result[0].text)
        assert "error" in text

    @pytest.mark.anyio
    async def test_returns_entries(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, "clip1.mp4").write_text("test")
            Path(tmpdir, "clip2.mp4").write_text("test2")
            result = await _list_game_clipper_exports(tmpdir)
            entries = json.loads(result[0].text)
            assert len(entries) == 2
            filenames = [e["filename"] for e in entries]
            assert "clip1.mp4" in filenames
            assert "clip2.mp4" in filenames


class TestReadRenderLogs:
    @pytest.mark.anyio
    async def test_file_not_found(self):
        result = await _read_render_logs("/nonexistent/render.log", 50)
        text = json.loads(result[0].text)
        assert "error" in text

    @pytest.mark.anyio
    async def test_reads_tail(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".log", delete=False) as f:
            for i in range(100):
                f.write(f"line {i}\n")
            tmp_path = f.name
        try:
            result = await _read_render_logs(tmp_path, 10)
            lines = result[0].text.strip().split("\n")
            assert len(lines) == 10
            assert lines[0] == "line 90"
            assert lines[-1] == "line 99"
        finally:
            os.unlink(tmp_path)


class TestRunFfmpegProbe:
    @pytest.mark.anyio
    async def test_ffprobe_not_found(self):
        with patch.object(subprocess, "run") as mock_run:
            mock_run.side_effect = FileNotFoundError()
            result = await _run_ffmpeg_probe("/tmp/test.mp4")
            text = json.loads(result[0].text)
            assert "ffprobe not found" in text["error"]

    @pytest.mark.anyio
    async def test_ffprobe_timeout(self):
        with patch.object(subprocess, "run") as mock_run:
            mock_run.side_effect = subprocess.TimeoutExpired(cmd="ffprobe", timeout=60)
            result = await _run_ffmpeg_probe("/tmp/test.mp4")
            text = json.loads(result[0].text)
            assert "timed out" in text["error"]


class TestRunReleaseCheck:
    @pytest.mark.anyio
    async def test_release_check_fails_on_missing_project(self):
        result = await _run_release_check("/nonexistent/project")
        report = json.loads(result[0].text)
        assert report["overall"] == "FAIL"

    @pytest.mark.anyio
    async def test_release_check_pass(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            for fname in ["main.py", "pyproject.toml", "config.yaml", "VERSION"]:
                Path(tmpdir, fname).write_text("dummy")
            Path(tmpdir, "src").mkdir()
            Path(tmpdir, "src", "__init__.py").write_text("")
            result = await _run_release_check(tmpdir)
            report = json.loads(result[0].text)
            assert report["overall"] == "PASS"


class TestSaveClipPipelineReport:
    @pytest.mark.anyio
    async def test_saves_report(self, monkeypatch):
        with tempfile.TemporaryDirectory() as tmpdir:
            reports_dir = Path(tmpdir, "reports")
            reports_dir.mkdir(parents=True, exist_ok=True)
            monkeypatch.setenv("GAME_CLIPPER_REPORTS_DIR", str(reports_dir))
            result = await _save_clip_pipeline_report(
                clip_name="test_clip",
                status="success",
                details="Pipeline completed",
                duration=42.5,
                issues=[],
            )
            data = json.loads(result[0].text)
            assert data["report"]["clip_name"] == "test_clip"
            assert data["report"]["status"] == "success"
            assert data["report"]["duration_seconds"] == 42.5
            assert "saved_to" in data
            saved_path = Path(data["saved_to"])
            assert saved_path.exists()
