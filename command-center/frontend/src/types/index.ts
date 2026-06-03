export interface Agent {
  id: string;
  name: string;
  role: string;
  status: string;
  purpose: string;
  allowedTools: string[];
  currentTask?: {
    title: string;
    description: string;
    project?: string;
  };
  lastActive: string;
  project?: string;
  outputFolder?: string;
  recentEvents?: Event[];
}

export interface McpServer {
  id: string;
  name: string;
  description: string;
  status: "healthy" | "degraded" | "error";
  containerStatus: string;
  tools: McpTool[];
  healthCheck?: string;
}

export interface McpTool {
  name: string;
  description: string;
  riskLevel: "low" | "medium" | "high";
}

export interface Task {
  id: string;
  title: string;
  description: string;
  status: "backlog" | "ready" | "in_progress" | "blocked" | "done" | "failed" | "waiting" | "pending";
  priority: "low" | "medium" | "high" | "critical";
  agent?: string;
  project?: string;
  createdAt: string;
  toolsUsed?: string[];
  filesTouched?: string[];
  output?: string;
  logsLink?: string;
}

export interface Workflow {
  id: string;
  name: string;
  description: string;
  steps: WorkflowStep[];
  status?: "pending" | "in_progress" | "completed" | "failed";
  startedAt?: string;
  completedAt?: string;
}

export interface WorkflowStep {
  name: string;
  description: string;
  agent?: string;
  tools?: string[];
  status?: "pending" | "in_progress" | "completed" | "failed";
  output?: string;
}

export interface Event {
  id: string;
  timestamp: string;
  source: string;
  severity: "info" | "warn" | "error";
  message: string;
  agent?: string;
  server?: string;
}

export interface Approval {
  id: string;
  requestedBy: string;
  action: string;
  reason: string;
  riskLevel: "low" | "medium" | "high" | "critical";
  affectedFiles?: string[];
  createdAt: string;
  resolvedAction?: "approved" | "denied";
}

export interface Handoff {
  id: string;
  from: string;
  to: string;
  task: string;
  context: string;
  status: "pending" | "accepted" | "completed" | "rejected";
  createdAt: string;
}

export interface Project {
  id: string;
  name: string;
  description: string;
  agents: string[];
  status: "active" | "paused" | "completed";
}

export interface DashboardStats {
  agentsOnline: number;
  totalServers: number;
  activeTasks: number;
  pendingApprovals: number;
  workflowsRunning: number;
  errors: number;
  recentEvents: Event[];
  agentStatusSummary: { name: string; status: string }[];
  serverHealthSummary: { name: string; status: string }[];
}

export interface LogEntry {
  id: string;
  timestamp: string;
  source: string;
  severity: "info" | "warn" | "error";
  message: string;
  agent?: string;
  server?: string;
}
