import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Activity,
  Server,
  CheckCircle2,
  AlertTriangle,
  Play,
  FileText,
  RefreshCw,
  Terminal,
  Users,
  Workflow,
} from "lucide-react";
import StatCard from "@/components/StatCard";
import StatusBadge from "@/components/StatusBadge";
import { useDashboard, useEvents } from "@/hooks/useApi";
import { mockEvents, mockAgents, mockServers } from "@/lib/mockData";
import { formatDate } from "@/lib/utils";

export default function Dashboard() {
  const navigate = useNavigate();
  const [systemHealthy] = useState(true);
  const { data: dashData } = useDashboard();
  const { data: apiEvents } = useEvents();

  const agentsOnline = dashData?.agents?.active ?? 4;
  const totalAgents = dashData?.agents?.total ?? 5;
  const totalServers = dashData?.servers?.total ?? 8;
  const activeTasks = dashData?.tasks?.active ?? 12;
  const pendingApprovals = dashData?.approvals?.pending ?? 3;
  const workflowsRunning = dashData?.workflows?.running ?? 2;
  const apiErrors = (apiEvents?.entries ?? []).filter((e: any) => e.severity === "ERROR").length || 1;

  const stats = [
    { icon: Users, label: "Agents Online", value: `${agentsOnline}/${totalAgents}`, trend: "active", color: "text-stealtho-green" },
    { icon: Server, label: "MCP Servers", value: `${totalServers}`, trend: "registered", color: "text-stealtho-cyan" },
    { icon: Activity, label: "Active Tasks", value: `${activeTasks}`, trend: "in progress", color: "text-stealtho-blue-light" },
    { icon: CheckCircle2, label: "Pending Approvals", value: `${pendingApprovals}`, trend: "needs review", color: "text-stealtho-amber" },
    { icon: Workflow, label: "Workflows Running", value: `${workflowsRunning}`, trend: "active", color: "text-stealtho-green" },
    { icon: AlertTriangle, label: "Errors", value: `${apiErrors}`, trend: "warning", color: "text-stealtho-red" },
  ];

  const recentEvents = (apiEvents?.entries ?? mockEvents).slice(0, 8);
  const agentSummary = mockAgents.map((a) => ({
    name: a.name,
    status: a.status,
    role: a.role,
    currentTask: a.currentTask,
  }));
  const serversUp = mockServers.filter((s) => s.status === "healthy").length;
  const serversDegraded = mockServers.filter((s) => s.status === "degraded").length;
  const serversDown = mockServers.filter((s) => s.status === "error").length;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">Mission Control</h1>
        <div className="flex items-center gap-2">
          <span
            className={`h-2.5 w-2.5 rounded-full ${systemHealthy ? "bg-stealtho-green animate-pulse" : "bg-stealtho-red"}`}
          />
          <span className="text-sm text-stealtho-green">
            {systemHealthy ? "All Systems Nominal" : "System Issues Detected"}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
        {stats.map((stat) => (
          <StatCard key={stat.label} {...stat} />
        ))}
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 rounded-lg border border-stealtho-border bg-stealtho-surface p-4">
          <h2 className="mb-3 text-sm font-semibold uppercase tracking-wider text-stealtho-gray-light">
            Recent Events
          </h2>
          <div className="space-y-1">
            {recentEvents.map((event) => (
              <div
                key={event.id}
                className="flex items-center gap-3 rounded px-2 py-1.5 text-sm hover:bg-stealtho-blue/20"
              >
                <StatusBadge status={event.severity} size="sm" />
                <span className="w-16 flex-shrink-0 text-xs text-stealtho-gray-light">
                  {formatDate(event.timestamp)}
                </span>
                <span className="w-20 flex-shrink-0 text-xs font-medium text-stealtho-cyan">
                  [{event.source}]
                </span>
                <span className="flex-1 truncate">{event.message}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="space-y-6">
          <div className="rounded-lg border border-stealtho-border bg-stealtho-surface p-4">
            <h2 className="mb-3 text-sm font-semibold uppercase tracking-wider text-stealtho-gray-light">
              Agent Status
            </h2>
            <div className="space-y-2">
              {agentSummary.map((agent) => (
                <div key={agent.name} className="flex items-center justify-between text-sm">
                  <div className="flex items-center gap-2">
                    <StatusBadge status={agent.status} size="sm" />
                    <span>{agent.name}</span>
                  </div>
                  <span className="text-xs text-stealtho-gray-light">{agent.role}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-lg border border-stealtho-border bg-stealtho-surface p-4">
            <h2 className="mb-3 text-sm font-semibold uppercase tracking-wider text-stealtho-gray-light">
              Server Health
            </h2>
            <div className="space-y-2 text-sm">
              <div className="flex items-center justify-between">
                <span className="flex items-center gap-2">
                  <span className="h-2 w-2 rounded-full bg-stealtho-green" />
                  Healthy
                </span>
                <span>{serversUp}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="flex items-center gap-2">
                  <span className="h-2 w-2 rounded-full bg-stealtho-amber" />
                  Degraded
                </span>
                <span>{serversDegraded}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="flex items-center gap-2">
                  <span className="h-2 w-2 rounded-full bg-stealtho-red" />
                  Down
                </span>
                <span>{serversDown}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="flex flex-wrap gap-3">
        <button
          onClick={async () => {
            const res = await fetch("/api/health");
            const data = await res.json();
            alert(`System: ${data.status}\nDatabase: ${data.checks?.database}\nDocker: ${data.checks?.docker}\nData: ${data.checks?.data}`);
          }}
          className="inline-flex items-center gap-2 rounded-md border border-stealtho-cyan/30 bg-stealtho-cyan/10 px-4 py-2 text-sm font-medium text-stealtho-cyan transition hover:bg-stealtho-cyan/20"
        >
          <RefreshCw className="h-4 w-4" />
          Run Health Check
        </button>
        <button
          onClick={() => navigate("/logs")}
          className="inline-flex items-center gap-2 rounded-md border border-stealtho-border bg-stealtho-surface px-4 py-2 text-sm font-medium text-gray-300 transition hover:bg-stealtho-blue/20"
        >
          <FileText className="h-4 w-4" />
          View Logs
        </button>
        <button
          onClick={() => navigate("/workflows")}
          className="inline-flex items-center gap-2 rounded-md border border-stealtho-border bg-stealtho-surface px-4 py-2 text-sm font-medium text-gray-300 transition hover:bg-stealtho-blue/20"
        >
          <Play className="h-4 w-4" />
          Start Workflow
        </button>
        <button
          onClick={() => navigate("/tasks")}
          className="inline-flex items-center gap-2 rounded-md border border-stealtho-border bg-stealtho-surface px-4 py-2 text-sm font-medium text-gray-300 transition hover:bg-stealtho-blue/20"
        >
          <Terminal className="h-4 w-4" />
          Task Board
        </button>
      </div>
    </div>
  );
}
