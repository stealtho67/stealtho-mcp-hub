"""Seed the command center database with initial agent and workflow data."""
import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.db.database import SessionLocal, init_db, engine
from src.db.models import Base, Agent, McpServer, McpTool, Task, Workflow, WorkflowStep, Event, Approval, Project, Setting


def seed():
    init_db()
    db = SessionLocal()

    existing = db.query(Agent).count()
    if existing > 0:
        print("Database already seeded. Run with --force to re-seed.")
        db.close()
        return

    print("Seeding agents...")
    agents = [
        Agent(
            id="opencode",
            name="OpenCode",
            display_name="OpenCode",
            role="System Engineer",
            purpose="Build infrastructure, Docker MCP servers, command center, system reliability, deployment, debugging, and shared tool architecture.",
            status="online",
            current_task="Orchestrating MCP Hub maintenance",
            current_project="System Coordination",
            last_seen=datetime.datetime.utcnow(),
            output_folder="workspace/agent-outputs/opencode/",
        ),
        Agent(
            id="codex",
            name="Codex",
            display_name="Codex",
            role="Product Coding Agent",
            purpose="Build and improve the StealthO AI Game Clipper, content creation engine, clip detection, editing/rendering, export pipeline.",
            status="working",
            current_task="Refactoring pipeline scripts",
            current_project="Pipeline System",
            last_seen=datetime.datetime.utcnow(),
            output_folder="workspace/agent-outputs/codex/",
        ),
        Agent(
            id="claude-code",
            name="ClaudeCode",
            display_name="ClaudeCode",
            role="Content System Agent",
            purpose="Build money-generation systems, content systems, social media content pipelines, shorts workflows, and automation ideas.",
            status="online",
            current_task="Researching MCP alternatives",
            current_project="Research",
            last_seen=datetime.datetime.utcnow(),
            output_folder="workspace/agent-outputs/claudecode/",
        ),
        Agent(
            id="hermes",
            name="Hermes",
            display_name="Hermes",
            role="Workflow Strategist",
            purpose="Plan workflows, coordinate task handoffs, write system prompts, organize agents, and document operations.",
            status="waiting",
            current_task="Planning Q3 content strategy",
            current_project="Marketing",
            last_seen=datetime.datetime.utcnow(),
            output_folder="workspace/agent-outputs/hermes/",
        ),
        Agent(
            id="agent-zero",
            name="Agent Zero",
            display_name="Agent Zero",
            role="Autonomous Execution Agent",
            purpose="Run controlled workflows, inspect tasks, perform safe automations, and assist with operations.",
            status="offline",
            current_task="",
            current_project="System Maintenance",
            last_seen=datetime.datetime.utcnow() - datetime.timedelta(days=1),
            output_folder="workspace/agent-outputs/agent-zero/",
        ),
    ]
    for a in agents:
        db.add(a)
    db.flush()

    print("Seeding MCP servers...")
    servers_data = [
        {"id": "filesystem-safe", "name": "Filesystem Safe MCP", "description": "Safe filesystem access for approved workspace folders", "status": "running", "health": "healthy"},
        {"id": "agent-workspace", "name": "Agent Workspace MCP", "description": "Shared agent workspace for task reports, handoffs, and notes", "status": "running", "health": "healthy"},
        {"id": "youtube-transcript", "name": "YouTube Transcript MCP", "description": "Extract and analyze YouTube video transcripts", "status": "running", "health": "healthy"},
        {"id": "github-tools", "name": "GitHub Tools MCP", "description": "Safe GitHub repository inspection and management", "status": "running", "health": "healthy"},
        {"id": "web-research", "name": "Web Research MCP", "description": "Controlled web research with rate limits and safe output", "status": "running", "health": "healthy"},
        {"id": "docker-control", "name": "Docker Control MCP", "description": "Inspect and manage Docker MCP infrastructure", "status": "running", "health": "healthy"},
        {"id": "game-clipper-tools", "name": "Game Clipper Tools MCP", "description": "Support tools for the StealthO AI Game Clipper", "status": "running", "health": "healthy"},
        {"id": "stealtho-project-tools", "name": "StealthO Project Tools MCP", "description": "Shared StealthO project management tools", "status": "running", "health": "healthy"},
    ]
    for sd in servers_data:
        server = McpServer(
            id=sd["id"],
            name=sd["name"],
            description=sd["description"],
            status=sd["status"],
            health=sd["health"],
            enabled=True,
            last_checked=datetime.datetime.utcnow(),
        )
        db.add(server)
        db.flush()

        tool_map = {
            "filesystem-safe": [
                ("list_files", "List directory contents", "low"),
                ("read_file", "Read file contents", "low"),
                ("write_file", "Write content to file", "medium"),
                ("create_folder", "Create new directory", "low"),
                ("search_files", "Search files by pattern", "low"),
                ("move_file", "Move or rename file", "medium"),
                ("copy_file", "Copy file", "low"),
                ("get_file_info", "Get file metadata", "low"),
            ],
            "agent-workspace": [
                ("create_task_file", "Create task status file", "low"),
                ("update_task_status", "Update task status", "low"),
                ("create_agent_note", "Create agent note", "low"),
                ("read_agent_notes", "Read agent notes", "low"),
                ("write_handoff", "Write agent handoff", "low"),
                ("list_active_projects", "List active projects", "low"),
                ("save_research", "Save research report", "low"),
                ("save_build_report", "Save build report", "low"),
                ("save_debug_report", "Save debug report", "low"),
            ],
            "youtube-transcript": [
                ("get_transcript", "Get YouTube transcript", "low"),
                ("get_video_metadata", "Get video metadata", "low"),
                ("get_timed_transcript", "Get timed transcript", "low"),
                ("summarize_video", "Summarize video content", "low"),
                ("extract_steps_from_video", "Extract steps from video", "low"),
            ],
            "github-tools": [
                ("list_repos", "List repositories", "low"),
                ("read_repo_file", "Read repository file", "low"),
                ("search_repo", "Search repository", "low"),
                ("create_branch", "Create branch", "medium"),
                ("create_issue", "Create issue", "medium"),
                ("create_pull_request", "Create pull request", "high"),
                ("read_issues", "Read issues", "low"),
                ("read_pull_requests", "Read pull requests", "low"),
            ],
            "web-research": [
                ("search_web", "Search the web", "low"),
                ("fetch_url", "Fetch URL content", "low"),
                ("summarize_page", "Summarize page", "low"),
                ("extract_links", "Extract links", "low"),
                ("save_research_report", "Save research report", "low"),
            ],
            "docker-control": [
                ("list_containers", "List Docker containers", "low"),
                ("list_images", "List Docker images", "low"),
                ("build_server_image", "Build server image", "medium"),
                ("restart_server", "Restart server container", "high"),
                ("view_logs", "View container logs", "low"),
                ("inspect_container", "Inspect container", "low"),
                ("run_health_check", "Run health check", "low"),
            ],
            "game-clipper-tools": [
                ("inspect_video_file", "Inspect video file", "low"),
                ("list_game_clipper_exports", "List exports", "low"),
                ("read_render_logs", "Read render logs", "low"),
                ("run_ffmpeg_probe", "Run FFmpeg probe", "low"),
                ("run_release_check", "Run release check", "medium"),
                ("save_clip_pipeline_report", "Save clip report", "low"),
            ],
            "stealtho-project-tools": [
                ("create_project_plan", "Create project plan", "low"),
                ("create_release_checklist", "Create release checklist", "low"),
                ("inspect_project_structure", "Inspect project structure", "low"),
                ("generate_debug_report", "Generate debug report", "low"),
                ("save_product_context", "Save product context", "low"),
                ("list_stealtho_projects", "List projects", "low"),
            ],
        }
        for tool_name, tool_desc, risk in tool_map.get(sd["id"], []):
            t = McpTool(server_id=sd["id"], name=tool_name, description=tool_desc, risk_level=risk)
            db.add(t)
    db.flush()

    print("Seeding tasks...")
    tasks = [
        Task(id="task-1", title="Audit MCP Server Security", description="Review all MCP server configurations for security vulnerabilities.", status="in_progress", priority="high", project="System Maintenance", agent_id="codex", created_at=datetime.datetime.utcnow() - datetime.timedelta(hours=1)),
        Task(id="task-2", title="Refactor Lead Pipeline v2", description="Update lead generation pipeline to use new API endpoints.", status="in_progress", priority="high", project="Pipeline System", agent_id="codex", created_at=datetime.datetime.utcnow() - datetime.timedelta(hours=2)),
        Task(id="task-3", title="Research MCP Framework Comparison", description="Compare StealthO MCP Hub vs alternatives.", status="done", priority="medium", project="Research", agent_id="claude-code", created_at=datetime.datetime.utcnow() - datetime.timedelta(days=1)),
        Task(id="task-4", title="Q3 Content Strategy Outline", description="Create outline for Q3 content strategy.", status="waiting", priority="medium", project="Marketing", agent_id="hermes", created_at=datetime.datetime.utcnow() - datetime.timedelta(hours=12)),
        Task(id="task-5", title="Agent Handoff Protocol", description="Implement handoff protocol between agents.", status="in_progress", priority="high", project="Core System", agent_id="opencode", created_at=datetime.datetime.utcnow() - datetime.timedelta(hours=5)),
    ]
    for t in tasks:
        db.add(t)

    print("Seeding events...")
    now = datetime.datetime.utcnow()
    events = [
        Event(event_type="task.updated", agent_id="codex", severity="info", message="Task 'Refactor Pipeline Scripts' updated - 3 files changed", timestamp=now - datetime.timedelta(seconds=15)),
        Event(event_type="agent.delegated", agent_id="opencode", severity="info", message="Delegated health check to Agent Zero", timestamp=now - datetime.timedelta(seconds=45)),
        Event(event_type="server.warning", server_id="web-research", severity="warn", message="Rate limit approaching - 85/100 requests", timestamp=now - datetime.timedelta(seconds=90)),
        Event(event_type="workflow.started", agent_id="opencode", severity="info", message="Workflow 'Build MCP Server' started", timestamp=now - datetime.timedelta(hours=2)),
        Event(event_type="approval.created", agent_id="codex", severity="info", message="Approval request: Delete stale log files", timestamp=now - datetime.timedelta(minutes=30)),
    ]
    for e in events:
        db.add(e)

    print("Seeding approvals...")
    approvals = [
        Approval(id="app-1", requested_by="Codex", action="Delete stale log files", reason="Clean up /var/log/ containing 2.3GB of rotated logs older than 30 days.", risk_level="low", affected_files='["/var/log/old-*.gz"]', status="pending", created_at=now - datetime.timedelta(minutes=30)),
        Approval(id="app-2", requested_by="ClaudeCode", action="Install new npm package", reason="Need puppeteer-extra for advanced web scraping capabilities.", risk_level="medium", affected_files='["package.json", "package-lock.json"]', status="pending", created_at=now - datetime.timedelta(hours=1)),
        Approval(id="app-3", requested_by="OpenCode", action="Restart Fetch MCP Server", reason="Fetch MCP container has crashed 3 times in the last hour.", risk_level="high", affected_files='["servers/fetch-mcp/Dockerfile", "servers/fetch-mcp/index.js"]', status="pending", created_at=now - datetime.timedelta(minutes=10)),
    ]
    for a in approvals:
        db.add(a)

    print("Seeding projects...")
    projects = [
        Project(id="proj-1", name="MCP Hub", description="Docker MCP Server Hub infrastructure", status="active"),
        Project(id="proj-2", name="AI Game Clipper", description="StealthO AI Game Clipper application", status="active"),
        Project(id="proj-3", name="Pipeline System", description="Lead generation pipeline system", status="active"),
        Project(id="proj-4", name="Command Center", description="Visual agent command center dashboard", status="active"),
    ]
    for p in projects:
        db.add(p)

    print("Seeding settings...")
    settings = [
        Setting(key="command_center_name", value="StealthO Agent Command Center"),
        Setting(key="refresh_rate", value="30"),
        Setting(key="auto_refresh", value="true"),
        Setting(key="show_notifications", value="true"),
        Setting(key="theme", value="dark"),
        Setting(key="compact_mode", value="false"),
        Setting(key="approval_mode", value="strict"),
        Setting(key="auto_approve_low_risk", value="true"),
        Setting(key="max_retries", value="3"),
        Setting(key="max_runtime_minutes", value="60"),
        Setting(key="gateway_mode", value="local"),
        Setting(key="mcp_host", value="localhost"),
        Setting(key="mcp_port", value="8080"),
        Setting(key="expose_dashboard", value="false"),
        Setting(key="workspace_path", value="C:\\AI-Agent-Workspace"),
    ]
    for s in settings:
        db.add(s)

    db.commit()
    db.close()
    print("Database seeded successfully!")
    print(f"  - {len(agents)} agents")
    print(f"  - {len(servers_data)} MCP servers")
    print(f"  - {len([t for t in tool_map.values() for _ in t])} tools")
    print(f"  - {len(tasks)} tasks")
    print(f"  - {len(events)} events")
    print(f"  - {len(approvals)} approvals")
    print(f"  - {len(projects)} projects")
    print(f"  - {len(settings)} settings")


if __name__ == "__main__":
    force = "--force" in sys.argv
    seed()
