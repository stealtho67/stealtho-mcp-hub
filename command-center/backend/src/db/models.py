import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from src.db.database import Base


class Agent(Base):
    __tablename__ = "agents"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    display_name = Column(String, nullable=True)
    role = Column(String, nullable=True)
    purpose = Column(Text, nullable=True)
    status = Column(String, default="idle")
    current_task = Column(String, nullable=True)
    current_project = Column(String, nullable=True)
    last_seen = Column(DateTime, nullable=True)
    output_folder = Column(String, nullable=True)
    health_status = Column(String, default="unknown")

    events = relationship("Event", back_populates="agent", lazy="selectin")


class McpServer(Base):
    __tablename__ = "mcp_servers"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    image = Column(String, nullable=True)
    container_id = Column(String, nullable=True)
    status = Column(String, default="unknown")
    health = Column(String, default="unknown")
    enabled = Column(Boolean, default=True)
    last_checked = Column(DateTime, nullable=True)

    tools = relationship("McpTool", back_populates="server", lazy="selectin", cascade="all, delete-orphan")


class McpTool(Base):
    __tablename__ = "mcp_tools"

    id = Column(Integer, primary_key=True, autoincrement=True)
    server_id = Column(String, ForeignKey("mcp_servers.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    risk_level = Column(String, default="low")
    requires_approval = Column(Boolean, default=False)

    server = relationship("McpServer", back_populates="tools")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    project = Column(String, nullable=True)
    agent_id = Column(String, nullable=True)
    status = Column(String, default="pending")
    priority = Column(String, default="medium")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    logs = Column(Text, nullable=True)


class Workflow(Base):
    __tablename__ = "workflows"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    steps_json = Column(Text, nullable=True)
    status = Column(String, default="draft")
    current_step = Column(Integer, default=0)
    assigned_agents = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    steps = relationship("WorkflowStep", back_populates="workflow", lazy="selectin", cascade="all, delete-orphan")


class WorkflowStep(Base):
    __tablename__ = "workflow_steps"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workflow_id = Column(String, ForeignKey("workflows.id"), nullable=False)
    step_number = Column(Integer, nullable=False)
    name = Column(String, nullable=False)
    agent_id = Column(String, nullable=True)
    tool_name = Column(String, nullable=True)
    status = Column(String, default="pending")
    output = Column(Text, nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    workflow = relationship("Workflow", back_populates="steps")


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_type = Column(String, nullable=False)
    agent_id = Column(String, ForeignKey("agents.id"), nullable=True)
    server_id = Column(String, nullable=True)
    workflow_id = Column(String, nullable=True)
    task_id = Column(String, nullable=True)
    severity = Column(String, default="info")
    message = Column(Text, nullable=False)
    metadata_json = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    agent = relationship("Agent", back_populates="events")


class Approval(Base):
    __tablename__ = "approvals"

    id = Column(String, primary_key=True)
    requested_by = Column(String, nullable=False)
    action = Column(String, nullable=False)
    reason = Column(Text, nullable=True)
    risk_level = Column(String, default="low")
    affected_files = Column(Text, nullable=True)
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)


class Handoff(Base):
    __tablename__ = "handoffs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    from_agent = Column(String, nullable=False)
    to_agent = Column(String, nullable=False)
    task_summary = Column(Text, nullable=True)
    status = Column(String, default="pending")
    blockers = Column(Text, nullable=True)
    next_steps = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class Project(Base):
    __tablename__ = "projects"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String, default="active")
    last_activity = Column(DateTime, nullable=True)


class Setting(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String, unique=True, nullable=False)
    value = Column(Text, nullable=True)
