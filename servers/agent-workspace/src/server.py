import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field


WORKSPACE_PATH = Path(os.environ.get("WORKSPACE_PATH", "/workspace")).resolve()


def _safe_resolve(path: Path) -> Path:
    resolved = path.resolve()
    if WORKSPACE_PATH not in resolved.parents and resolved != WORKSPACE_PATH:
        raise PermissionError(f"Path traversal blocked: {path}")
    return resolved


def _ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def _sanitize_filename(name: str, max_len: int = 80) -> str:
    safe = re.sub(r"[^\w\- ]", "", name).strip()[:max_len]
    return safe or "untitled"


def _timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


mcp = FastMCP("agent-workspace")


# ── Models ──────────────────────────────────────────────────────────────────


class CreateTaskFileInput(BaseModel):
    agent_id: str
    task_title: str
    task_description: str
    project: str = "general"
    priority: str = "medium"


class UpdateTaskStatusInput(BaseModel):
    task_path: str
    new_status: str = Field(..., pattern=r"^(pending|in_progress|blocked|completed|failed)$")
    notes: str = ""


class CreateAgentNoteInput(BaseModel):
    agent_id: str
    title: str
    content: str


class ReadAgentNotesInput(BaseModel):
    agent_id: str


class WriteHandoffInput(BaseModel):
    from_agent: str
    to_agent: str
    task_summary: str
    status: str = "in_progress"
    blockers: str = ""
    next_steps: str = ""


class SaveResearchInput(BaseModel):
    title: str
    source: str
    content: str
    tags: List[str] = []


class SaveBuildReportInput(BaseModel):
    project: str
    component: str
    status: str = "unknown"
    details: str = ""
    files_changed: List[str] = []


class SaveDebugReportInput(BaseModel):
    project: str
    issue: str
    logs: str = ""
    environment: str = ""
    resolution: str = ""


# ── Tools ───────────────────────────────────────────────────────────────────


@mcp.tool(name="create_task_file")
def create_task_file(input: CreateTaskFileInput) -> str:
    agent = _sanitize_filename(input.agent_id)
    title = _sanitize_filename(input.task_title)
    ts = _timestamp()

    task_dir = _ensure_dir(WORKSPACE_PATH / "agent-outputs" / agent / "tasks")
    fname = f"{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{title}.md"
    path = task_dir / fname
    _safe_resolve(path)

    content = f"""# Task: {input.task_title}

**Agent:** {input.agent_id}
**Project:** {input.project}
**Priority:** {input.priority}
**Created:** {ts}
**Status:** pending

## Description

{input.task_description}

## Updates

"""
    path.write_text(content, encoding="utf-8")
    return f"Task file created: {path}"


@mcp.tool(name="update_task_status")
def update_task_status(input: UpdateTaskStatusInput) -> str:
    path = _safe_resolve(Path(input.task_path))
    if not path.exists():
        raise FileNotFoundError(f"Task file not found: {path}")
    if not path.is_file():
        raise ValueError(f"Not a file: {path}")

    ts = _timestamp()
    header = f"### {ts}\n- **Status:** {input.new_status}\n"
    if input.notes:
        header += f"- **Notes:** {input.notes}\n"
    header += "\n"

    with path.open("a", encoding="utf-8") as f:
        f.write(header)

    return f"Task updated to {input.new_status}: {path}"


@mcp.tool(name="create_agent_note")
def create_agent_note(input: CreateAgentNoteInput) -> str:
    agent = _sanitize_filename(input.agent_id)
    title = _sanitize_filename(input.title)
    ts = _timestamp()

    notes_dir = _ensure_dir(WORKSPACE_PATH / "agent-outputs" / agent / "notes")
    fname = f"{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{title}.md"
    path = notes_dir / fname
    _safe_resolve(path)

    content = f"""# {input.title}

**Agent:** {input.agent_id}
**Created:** {ts}

---

{input.content}
"""
    path.write_text(content, encoding="utf-8")
    return f"Note created: {path}"


@mcp.tool(name="read_agent_notes")
def read_agent_notes(input: ReadAgentNotesInput) -> str:
    agent = _sanitize_filename(input.agent_id)
    notes_dir = WORKSPACE_PATH / "agent-outputs" / agent / "notes"
    _safe_resolve(notes_dir)

    if not notes_dir.exists():
        return f"No notes found for agent '{input.agent_id}'."

    entries = []
    for f in sorted(notes_dir.iterdir()):
        if f.suffix == ".md":
            mtime = datetime.fromtimestamp(f.stat().st_mtime, tz=timezone.utc).isoformat()
            entries.append(f"- `{f.name}` ({mtime})")

    if not entries:
        return f"No notes found for agent '{input.agent_id}'."

    return f"## Notes for agent `{input.agent_id}`\n\n" + "\n".join(entries)


@mcp.tool(name="write_handoff")
def write_handoff(input: WriteHandoffInput) -> str:
    ts = _timestamp()
    handoffs_dir = _ensure_dir(WORKSPACE_PATH / "handoffs")
    fname = f"handoff_{input.from_agent}_to_{input.to_agent}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.md"
    path = handoffs_dir / fname
    _safe_resolve(path)

    content = f"""# Handoff: {input.from_agent} → {input.to_agent}

**Timestamp:** {ts}
**From:** {input.from_agent}
**To:** {input.to_agent}
**Status:** {input.status}

## Task Summary

{input.task_summary}

## Blockers

{input.blockers or "None"}

## Next Steps

{input.next_steps or "TBD"}
"""
    path.write_text(content, encoding="utf-8")
    return f"Handoff written: {path}"


@mcp.tool(name="list_active_projects")
def list_active_projects() -> str:
    projects_dir = WORKSPACE_PATH / "projects"
    if not projects_dir.exists():
        return "No projects directory found."

    projects = sorted(
        [p.name for p in projects_dir.iterdir() if p.is_dir()],
    )

    if not projects:
        return "No active projects found."

    return "## Active Projects\n\n" + "\n".join(f"- {p}" for p in projects)


@mcp.tool(name="save_research")
def save_research(input: SaveResearchInput) -> str:
    title = _sanitize_filename(input.title)
    ts = _timestamp()
    ts_short = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    research_dir = _ensure_dir(WORKSPACE_PATH / "research")
    fname = f"{ts_short}_{title}.md"
    path = research_dir / fname
    _safe_resolve(path)

    tags_line = ", ".join(input.tags) if input.tags else "None"
    content = f"""# Research: {input.title}

**Date:** {ts}
**Source:** {input.source}
**Tags:** {tags_line}

---

{input.content}
"""
    path.write_text(content, encoding="utf-8")
    return f"Research saved: {path}"


@mcp.tool(name="save_build_report")
def save_build_report(input: SaveBuildReportInput) -> str:
    ts = _timestamp()
    ts_short = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    reports_dir = _ensure_dir(WORKSPACE_PATH / "reports")
    fname = f"build_{input.project}_{input.component}_{ts_short}.md"
    path = reports_dir / fname
    _safe_resolve(path)

    files_list = "\n".join(f"- `{f}`" for f in input.files_changed) if input.files_changed else "None"
    content = f"""# Build Report: {input.project} / {input.component}

**Date:** {ts}
**Status:** {input.status}

## Details

{input.details or "No details provided."}

## Files Changed

{files_list}
"""
    path.write_text(content, encoding="utf-8")
    return f"Build report saved: {path}"


@mcp.tool(name="save_debug_report")
def save_debug_report(input: SaveDebugReportInput) -> str:
    ts = _timestamp()
    ts_short = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    reports_dir = _ensure_dir(WORKSPACE_PATH / "reports")
    fname = f"debug_{input.project}_{ts_short}.md"
    path = reports_dir / fname
    _safe_resolve(path)

    content = f"""# Debug Report: {input.project}

**Date:** {ts}

## Issue

{input.issue}

## Environment

{input.environment or "Not specified"}

## Logs

```
{input.logs or "No logs provided."}
```

## Resolution

{input.resolution or "Not yet resolved."}
"""
    path.write_text(content, encoding="utf-8")
    return f"Debug report saved: {path}"


# ── Entry Point ──────────────────────────────────────────────────────────────


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
