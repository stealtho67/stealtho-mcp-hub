import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel

logger = logging.getLogger("stealtho-project-tools")

WORKSPACE_ROOT = Path("/workspace")
PROJECTS_DIR = WORKSPACE_ROOT / "projects"
REPORTS_DIR = WORKSPACE_ROOT / "reports"

mcp = FastMCP(
    "stealtho-project-tools",
    instructions="StealthO product management tools for project planning, release checklists, and project inspection.",
)


class Milestone(BaseModel):
    name: str
    description: str
    deadline: str


class ChecklistItem(BaseModel):
    task: str
    owner: str
    required: bool = True


def _validate_project_path(project_name: str) -> Path:
    normalized = project_name.replace("\\", "/")
    if ".." in normalized.split("/"):
        raise ValueError("Path traversal detected: '..' is not allowed in project name")
    if "/" in normalized or "\\" in normalized:
        raise ValueError("Project name must be a single directory name")
    candidate = (PROJECTS_DIR / project_name).resolve()
    projects_resolved = PROJECTS_DIR.resolve()
    if not str(candidate).startswith(str(projects_resolved)):
        raise PermissionError(f"Access denied: project path outside workspace/projects/")
    return candidate


def _validate_path_under_workspace(path: Path) -> Path:
    resolved = path.resolve()
    ws_resolved = WORKSPACE_ROOT.resolve()
    if not str(resolved).startswith(str(ws_resolved)):
        raise PermissionError(f"Access denied: path '{resolved}' is outside workspace root")
    return resolved


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


@mcp.tool()
def create_project_plan(
    project_name: str,
    title: str,
    goals: list[str],
    milestones: list[dict[str, Any]],
    risks: list[str],
) -> str:
    """Create a project plan markdown file for a StealthO project."""
    proj_path = _validate_project_path(project_name)
    _ensure_dir(proj_path)

    lines: list[str] = []
    lines.append(f"# {title}")
    lines.append("")
    lines.append(f"**Project:** {project_name}")
    lines.append(f"**Created:** {_timestamp()}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Goals")
    lines.append("")
    for g in goals:
        lines.append(f"- {g}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Milestones")
    lines.append("")

    parsed_milestones = [Milestone(**m) for m in milestones]
    for i, ms in enumerate(parsed_milestones, 1):
        lines.append(f"### {i}. {ms.name}")
        lines.append(f"**Description:** {ms.description}")
        lines.append(f"**Deadline:** {ms.deadline}")
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("## Risks")
    lines.append("")
    for r in risks:
        lines.append(f"- {r}")
    lines.append("")

    content = "\n".join(lines)
    plan_path = proj_path / "plan.md"
    plan_path.write_text(content, encoding="utf-8")
    return f"Project plan created at '{plan_path}'"


@mcp.tool()
def create_release_checklist(
    project_name: str,
    version: str,
    items: list[dict[str, Any]],
) -> str:
    """Create a release checklist markdown file for a StealthO project."""
    proj_path = _validate_project_path(project_name)
    _ensure_dir(proj_path)

    parsed_items = [ChecklistItem(**i) for i in items]

    lines: list[str] = []
    lines.append(f"# Release Checklist v{version}")
    lines.append("")
    lines.append(f"**Project:** {project_name}")
    lines.append(f"**Created:** {_timestamp()}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Checklist")
    lines.append("")

    for i, item in enumerate(parsed_items, 1):
        required_tag = "**[REQUIRED]**" if item.required else ""
        lines.append(f"{i}. [ ] {item.task} — **{item.owner}** {required_tag}")
        lines.append("")

    content = "\n".join(lines)
    checklist_path = proj_path / f"release-checklist-v{version}.md"
    checklist_path.write_text(content, encoding="utf-8")
    return f"Release checklist created at '{checklist_path}'"


@mcp.tool()
def inspect_project_structure(project_name: str) -> str:
    """List the directory tree of a StealthO project."""
    proj_path = _validate_project_path(project_name)

    if not proj_path.exists():
        raise FileNotFoundError(f"Project directory does not exist: '{proj_path}'")
    if not proj_path.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: '{proj_path}'")

    lines: list[str] = []
    lines.append(f"# Project Structure: {project_name}")
    lines.append("")
    _walk_tree(proj_path, proj_path, lines)
    return "\n".join(lines)


def _walk_tree(root: Path, current: Path, lines: list[str], prefix: str = "") -> None:
    entries = sorted(current.iterdir(), key=lambda e: (not e.is_dir(), e.name.lower()))
    for i, entry in enumerate(entries):
        is_last = i == len(entries) - 1
        connector = "└── " if is_last else "├── "
        display = f"{entry.name}/" if entry.is_dir() else entry.name
        lines.append(f"{prefix}{connector}{display}")
        if entry.is_dir():
            extension = "    " if is_last else "│   "
            _walk_tree(root, entry, lines, prefix + extension)


@mcp.tool()
def generate_debug_report(
    project_name: str,
    issue_title: str,
    description: str,
    steps_to_reproduce: list[str],
    environment_info: dict[str, str],
    logs: list[str],
) -> str:
    """Generate a debug report markdown file for a StealthO project."""
    _validate_project_path(project_name)
    reports_proj_dir = REPORTS_DIR
    _ensure_dir(reports_proj_dir)

    ts = _timestamp()
    lines: list[str] = []
    lines.append(f"# Debug Report: {issue_title}")
    lines.append("")
    lines.append(f"**Project:** {project_name}")
    lines.append(f"**Date:** {ts}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Description")
    lines.append("")
    lines.append(description)
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Steps to Reproduce")
    lines.append("")
    for i, step in enumerate(steps_to_reproduce, 1):
        lines.append(f"{i}. {step}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Environment")
    lines.append("")
    for key, value in environment_info.items():
        lines.append(f"- **{key}:** {value}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Logs")
    lines.append("")
    lines.append("```")
    for log in logs:
        lines.append(log)
    lines.append("```")
    lines.append("")

    content = "\n".join(lines)
    report_path = reports_proj_dir / f"debug-{project_name}-{ts}.md"
    report_path.write_text(content, encoding="utf-8")
    return f"Debug report created at '{report_path}'"


@mcp.tool()
def save_product_context(
    project_name: str,
    context_type: str,
    content: str,
) -> str:
    """Save product context documentation (architecture, decisions, or roadmap)."""
    allowed_types = {"architecture", "decisions", "roadmap"}
    if context_type not in allowed_types:
        raise ValueError(
            f"Invalid context_type '{context_type}'. Must be one of: {', '.join(sorted(allowed_types))}"
        )

    proj_path = _validate_project_path(project_name)
    context_dir = proj_path / "context"
    _ensure_dir(context_dir)

    ts = _timestamp()
    lines: list[str] = []
    lines.append(f"# {context_type.title()} — {project_name}")
    lines.append("")
    lines.append(f"**Type:** {context_type}")
    lines.append(f"**Saved:** {ts}")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(content)
    lines.append("")

    body = "\n".join(lines)
    ctx_path = context_dir / f"{context_type}-{ts}.md"
    ctx_path.write_text(body, encoding="utf-8")
    return f"Product context saved at '{ctx_path}'"


@mcp.tool()
def list_stealtho_projects() -> list[dict[str, Any]]:
    """List all StealthO projects with basic info."""
    projects_resolved = PROJECTS_DIR.resolve()

    if not projects_resolved.exists():
        return []

    projects: list[dict[str, Any]] = []
    for entry in sorted(projects_resolved.iterdir()):
        if not entry.is_dir():
            continue
        try:
            _validate_path_under_workspace(entry)
        except PermissionError:
            continue

        stat = entry.stat()
        has_plan = (entry / "plan.md").is_file()
        has_readme = (entry / "README.md").is_file()
        last_modified = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat()

        projects.append({
            "name": entry.name,
            "has_plan": has_plan,
            "has_readme": has_readme,
            "last_modified": last_modified,
        })

    return projects


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
