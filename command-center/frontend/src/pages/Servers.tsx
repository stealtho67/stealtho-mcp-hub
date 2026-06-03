import { useState } from "react";
import { Search, RefreshCw, FileText, Play } from "lucide-react";
import { useServers } from "@/hooks/useApi";
import { mockServers } from "@/lib/mockData";
import type { McpServer } from "@/types";

export default function Servers() {
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [expandedTools, setExpandedTools] = useState<string | null>(null);
  const { data: apiServers } = useServers();

  const statuses = ["all", "healthy", "degraded", "error"];
  const servers = (apiServers ?? mockServers).map((s: any) => ({
    ...s,
    status: s.health === "healthy" ? "healthy" : s.health === "degraded" ? "degraded" : "error",
  }));

  const filtered = servers.filter((s: any) => {
    if (statusFilter !== "all" && s.status !== statusFilter) return false;
    if (search && !s.name.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">MCP Servers</h1>
      </div>

      <div className="flex flex-wrap items-center gap-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            placeholder="Search servers..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-md border border-stealtho-border bg-stealtho-surface py-2 pl-10 pr-3 text-sm text-gray-200 placeholder-gray-500 outline-none focus:border-stealtho-cyan/50 focus:ring-1 focus:ring-stealtho-cyan/30"
          />
        </div>
        <div className="flex gap-1">
          {statuses.map((s) => (
            <button
              key={s}
              onClick={() => setStatusFilter(s)}
              className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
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

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        {filtered.map((server) => (
          <ServerCard
            key={server.id}
            server={server}
            expanded={expandedTools === server.id}
            onToggleTools={() =>
              setExpandedTools(expandedTools === server.id ? null : server.id)
            }
          />
        ))}
      </div>
    </div>
  );
}

function ServerCard({
  server,
  expanded,
  onToggleTools,
}: {
  server: McpServer;
  expanded: boolean;
  onToggleTools: () => void;
}) {
  const [restarting, setRestarting] = useState(false);

  const handleRestart = async () => {
    setRestarting(true);
    try {
      await fetch(`/api/servers/${server.id}/restart`, { method: "POST" });
    } catch {}
    setTimeout(() => setRestarting(false), 2000);
  };
  const statusStyle: Record<string, string> = {
    healthy: "border-l-stealtho-green bg-stealtho-green/5",
    degraded: "border-l-stealtho-amber bg-stealtho-amber/5",
    error: "border-l-stealtho-red bg-stealtho-red/5",
  };

  return (
    <div
      className={`rounded-lg border border-stealtho-border border-l-4 bg-stealtho-surface p-4 ${
        statusStyle[server.status] || "border-l-stealtho-gray"
      }`}
    >
      <div className="mb-3 flex items-start justify-between">
        <div>
          <h3 className="font-semibold text-white">{server.name}</h3>
          <p className="mt-0.5 text-xs text-stealtho-gray-light">{server.description}</p>
        </div>
        <div className="flex items-center gap-2">
          <span
            className={`rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wider ${
              server.status === "healthy"
                ? "bg-stealtho-green/20 text-stealtho-green"
                : server.status === "degraded"
                  ? "bg-stealtho-amber/20 text-stealtho-amber"
                  : "bg-stealtho-red/20 text-stealtho-red"
            }`}
          >
            {server.status}
          </span>
        </div>
      </div>

      <div className="mb-3 flex flex-wrap gap-3 text-xs text-stealtho-gray-light">
        <span>Container: {server.containerStatus}</span>
        <span>Tools: {server.tools.length}</span>
        {server.healthCheck && (
          <span title={server.healthCheck}>
            Health: {server.healthCheck.substring(0, 40)}...
          </span>
        )}
      </div>

      <button
        onClick={onToggleTools}
        className="mb-2 text-xs font-medium text-stealtho-cyan transition hover:text-stealtho-cyan/80"
      >
        {expanded ? "Hide tools" : `Show ${server.tools.length} tools`}
      </button>

      {expanded && (
        <div className="mb-3 space-y-1 rounded-md bg-stealtho-darker p-2">
          {server.tools.map((tool) => (
            <div
              key={tool.name}
              className="flex items-center justify-between rounded px-2 py-1 text-xs hover:bg-stealtho-blue/20"
            >
              <span className="font-medium text-gray-300">{tool.name}</span>
              <div className="flex items-center gap-2">
                <span className="text-stealtho-gray-light">{tool.description}</span>
                <span
                  className={`rounded px-1.5 py-0.5 text-[10px] font-medium ${
                    tool.riskLevel === "low"
                      ? "bg-stealtho-green/20 text-stealtho-green"
                      : tool.riskLevel === "medium"
                        ? "bg-stealtho-amber/20 text-stealtho-amber"
                        : "bg-stealtho-red/20 text-stealtho-red"
                  }`}
                >
                  {tool.riskLevel}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="flex gap-2">
        <button
          onClick={handleRestart}
          disabled={restarting}
          className="inline-flex items-center gap-1 rounded border border-stealtho-border px-3 py-1.5 text-xs font-medium text-gray-300 transition hover:bg-stealtho-blue/20 disabled:opacity-50"
        >
          <RefreshCw className={`h-3 w-3 ${restarting ? "animate-spin" : ""}`} />
          {restarting ? "Restarting..." : "Restart"}
        </button>
        <button className="inline-flex items-center gap-1 rounded border border-stealtho-border px-3 py-1.5 text-xs font-medium text-gray-300 transition hover:bg-stealtho-blue/20">
          <FileText className="h-3 w-3" />
          Logs
        </button>
        <button className="inline-flex items-center gap-1 rounded border border-stealtho-cyan/30 px-3 py-1.5 text-xs font-medium text-stealtho-cyan transition hover:bg-stealtho-cyan/10">
          <Play className="h-3 w-3" />
          Test
        </button>
      </div>
    </div>
  );
}
