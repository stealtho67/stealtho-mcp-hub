import { useState } from "react";
import { X, ExternalLink, Clock, Cpu } from "lucide-react";
import AgentCard from "@/components/AgentCard";
import StatusBadge from "@/components/StatusBadge";
import { useAgents } from "@/hooks/useApi";
import { mockAgents } from "@/lib/mockData";
import { formatDate } from "@/lib/utils";
import type { Agent } from "@/types";

export default function Agents() {
  const [selectedAgent, setSelectedAgent] = useState<Agent | null>(null);
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [roleFilter, setRoleFilter] = useState<string>("all");
  const { data: apiAgents } = useAgents();

  const agents: Agent[] = (apiAgents ?? mockAgents).map((a: any) => ({
    id: a.id || a.id,
    name: a.display_name || a.name,
    role: a.role || "Agent",
    status: a.status || "idle",
    purpose: a.purpose || "",
    allowedTools: a.allowedTools || [],
    currentTask: a.current_task ? { title: a.current_task, description: "", project: a.current_project } : undefined,
    lastActive: a.last_seen || new Date().toISOString(),
    project: a.current_project || "",
    outputFolder: a.output_folder || "",
  }));

  const statuses = ["all", "online", "working", "waiting", "offline"];
  const roles = ["all", ...new Set(agents.map((a: Agent) => a.role))];

  const filtered = agents.filter((a: Agent) => {
    if (statusFilter !== "all" && a.status !== statusFilter) return false;
    if (roleFilter !== "all" && a.role !== roleFilter) return false;
    return true;
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">Agents</h1>
      </div>

      <div className="flex flex-wrap gap-3">
        <div className="flex items-center gap-2">
          <span className="text-xs font-medium uppercase tracking-wider text-stealtho-gray-light">
            Status
          </span>
          <div className="flex gap-1">
            {statuses.map((s) => (
              <button
                key={s}
                onClick={() => setStatusFilter(s)}
                className={`rounded-md px-3 py-1 text-xs font-medium transition ${
                  statusFilter === s
                    ? "bg-stealtho-cyan/20 text-stealtho-cyan ring-1 ring-stealtho-cyan/30"
                    : "bg-stealtho-surface text-gray-400 hover:bg-stealtho-blue/20"
                }`}
              >
                {s.charAt(0).toUpperCase() + s.slice(1)}
              </button>
            ))}
          </div>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs font-medium uppercase tracking-wider text-stealtho-gray-light">
            Role
          </span>
          <div className="flex gap-1">
            {roles.map((r) => (
              <button
                key={r}
                onClick={() => setRoleFilter(r)}
                className={`rounded-md px-3 py-1 text-xs font-medium transition ${
                  roleFilter === r
                    ? "bg-stealtho-cyan/20 text-stealtho-cyan ring-1 ring-stealtho-cyan/30"
                    : "bg-stealtho-surface text-gray-400 hover:bg-stealtho-blue/20"
                }`}
              >
                {r === "all" ? "All" : r}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {filtered.map((agent) => (
          <AgentCard
            key={agent.id}
            agent={agent}
            onClick={() => setSelectedAgent(agent)}
            selected={selectedAgent?.id === agent.id}
          />
        ))}
      </div>

      {selectedAgent && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60">
          <div className="mx-4 max-h-[80vh] w-full max-w-2xl overflow-y-auto rounded-lg border border-stealtho-border bg-stealtho-surface p-6 shadow-2xl">
            <div className="mb-4 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-full bg-stealtho-blue text-sm font-bold text-stealtho-cyan">
                  {selectedAgent.name.charAt(0)}
                </div>
                <div>
                  <h2 className="text-lg font-semibold">{selectedAgent.name}</h2>
                  <p className="text-xs text-stealtho-gray-light">{selectedAgent.role}</p>
                </div>
                <StatusBadge status={selectedAgent.status} />
              </div>
              <button
                onClick={() => setSelectedAgent(null)}
                className="rounded p-1 text-gray-400 hover:bg-stealtho-blue/20 hover:text-white"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <div className="space-y-4">
              <div>
                <h3 className="mb-1 text-xs font-semibold uppercase tracking-wider text-stealtho-gray-light">
                  Purpose
                </h3>
                <p className="text-sm text-gray-300">{selectedAgent.purpose}</p>
              </div>

              <div>
                <h3 className="mb-1 text-xs font-semibold uppercase tracking-wider text-stealtho-gray-light">
                  Allowed Tools
                </h3>
                <div className="flex flex-wrap gap-1.5">
                  {selectedAgent.allowedTools.map((tool) => (
                    <span
                      key={tool}
                      className="rounded-md bg-stealtho-blue/30 px-2 py-0.5 text-xs font-medium text-stealtho-cyan"
                    >
                      {tool}
                    </span>
                  ))}
                </div>
              </div>

              {selectedAgent.currentTask && (
                <div>
                  <h3 className="mb-1 text-xs font-semibold uppercase tracking-wider text-stealtho-gray-light">
                    Current Task
                  </h3>
                  <div className="rounded-md bg-stealtho-blue/20 p-3 text-sm">
                    <p className="font-medium text-stealtho-cyan">{selectedAgent.currentTask.title}</p>
                    <p className="mt-1 text-gray-400">{selectedAgent.currentTask.description}</p>
                    {selectedAgent.currentTask.project && (
                      <p className="mt-1 text-xs text-stealtho-gray-light">
                        Project: {selectedAgent.currentTask.project}
                      </p>
                    )}
                  </div>
                </div>
              )}

              {selectedAgent.recentEvents && selectedAgent.recentEvents.length > 0 && (
                <div>
                  <h3 className="mb-1 text-xs font-semibold uppercase tracking-wider text-stealtho-gray-light">
                    Recent Events
                  </h3>
                  <div className="space-y-1">
                    {selectedAgent.recentEvents.slice(0, 5).map((evt) => (
                      <div key={evt.id} className="flex items-center gap-2 text-xs">
                        <StatusBadge status={evt.severity} size="sm" />
                        <span className="text-stealtho-gray-light">{formatDate(evt.timestamp)}</span>
                        <span className="text-gray-400">{evt.message}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="flex items-center gap-4 border-t border-stealtho-border pt-3 text-xs text-stealtho-gray-light">
                <span className="flex items-center gap-1">
                  <Clock className="h-3 w-3" />
                  Last active: {formatDate(selectedAgent.lastActive)}
                </span>
                {selectedAgent.project && (
                  <span className="flex items-center gap-1">
                    <Cpu className="h-3 w-3" />
                    Project: {selectedAgent.project}
                  </span>
                )}
                {selectedAgent.outputFolder && (
                  <a
                    href={selectedAgent.outputFolder}
                    className="flex items-center gap-1 text-stealtho-cyan hover:underline"
                  >
                    <ExternalLink className="h-3 w-3" />
                    Output folder
                  </a>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
