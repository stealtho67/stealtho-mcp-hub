import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("game-clipper-tools")


def _format_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 ** 3:
        return f"{size_bytes / 1024 ** 2:.1f} MB"
    else:
        return f"{size_bytes / 1024 ** 3:.2f} GB"


def _datetime_str(timestamp: float) -> str:
    return datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


@mcp.tool()
def inspect_video_file(file_path: str) -> str:
    """Get metadata about a video file (filename, size, existence, extension). Does NOT call ffprobe."""
    p = Path(file_path)
    result = {
        "filename": p.name,
        "size_mb": round(p.stat().st_size / (1024 * 1024), 2) if p.exists() else 0,
        "exists": p.exists(),
        "extension": p.suffix,
    }
    return json.dumps(result, indent=2)


@mcp.tool()
def list_game_clipper_exports(exports_path: str = "/workspace/game-clipper/exports") -> str:
    """List export files from the game clipper exports directory."""
    p = Path(exports_path)
    if not p.is_dir():
        return json.dumps({"error": f"Directory not found: {exports_path}"}, indent=2)
    entries = []
    for child in sorted(p.iterdir()):
        if child.is_file():
            stat = child.stat()
            entries.append({
                "filename": child.name,
                "size": _format_size(stat.st_size),
                "size_bytes": stat.st_size,
                "modified": _datetime_str(stat.st_mtime),
            })
    return json.dumps(entries, indent=2)


@mcp.tool()
def read_render_logs(log_path: str = "/workspace/game-clipper/logs/render.log", tail_lines: int = 50) -> str:
    """Read render log file contents (last N lines)."""
    p = Path(log_path)
    if not p.is_file():
        return json.dumps({"error": f"Log file not found: {log_path}"}, indent=2)
    with open(p, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()
    tail = lines[-tail_lines:] if len(lines) >= tail_lines else lines
    return "".join(tail)


@mcp.tool()
def run_ffmpeg_probe(file_path: str) -> str:
    """Run ffprobe against a video file and return JSON metadata."""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", file_path],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if result.returncode != 0:
            return json.dumps({"error": result.stderr.strip()}, indent=2)
        return result.stdout
    except FileNotFoundError:
        return json.dumps({"error": "ffprobe not found on system PATH"}, indent=2)
    except subprocess.TimeoutExpired:
        return json.dumps({"error": "ffprobe timed out after 60 seconds"}, indent=2)


@mcp.tool()
def run_release_check(project_path: str = "/workspace/game-clipper") -> str:
    """Run a release readiness check against the game clipper project."""
    pp = Path(project_path)
    checks = []
    key_files = ["main.py", "pyproject.toml", "config.yaml", "VERSION"]
    for kf in key_files:
        checks.append({
            "check": f"File exists: {kf}",
            "status": "PASS" if (pp / kf).exists() else "FAIL",
        })
    version_file = pp / "VERSION"
    if version_file.exists():
        version = version_file.read_text().strip()
        checks.append({"check": "Version file content", "status": f"version={version}"})
    else:
        checks.append({"check": "Version file content", "status": "MISSING"})
    pkg_dir = pp / "src"
    checks.append({
        "check": "Source directory exists",
        "status": "PASS" if pkg_dir.is_dir() else "FAIL",
    })
    report = {
        "project": project_path,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "checks": checks,
        "overall": "PASS" if all(c["status"] == "PASS" or c["check"].startswith("Version") for c in checks) else "FAIL",
    }
    return json.dumps(report, indent=2)


@mcp.tool()
def save_clip_pipeline_report(
    clip_name: str,
    status: str,
    details: str,
    duration: float,
    issues: list[str],
) -> str:
    """Save a clip pipeline report to workspace/reports/."""
    reports_dir = Path(os.environ.get("GAME_CLIPPER_REPORTS_DIR", "/workspace/reports"))
    reports_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in clip_name)
    report_path = reports_dir / f"clip_{safe_name}_{timestamp}.json"
    report = {
        "clip_name": clip_name,
        "status": status,
        "details": details,
        "duration_seconds": duration,
        "issues": issues,
        "reported_at": datetime.now(timezone.utc).isoformat(),
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return json.dumps({"saved_to": str(report_path), "report": report}, indent=2)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
