import { useState, useEffect } from "react";
import { Search, Play, Filter } from "lucide-react";
import StatusBadge from "@/components/StatusBadge";

const BASE_URL = import.meta.env.VITE_API_URL || "/api";

interface ToolEntry {
  name: string;
  server_name: string;
  server_id: string;
  description: string;
  risk_level: "low" | "medium" | "high";
  requires_approval: boolean;
  id: number;
}

const mockFallback: ToolEntry[] = [
  { id: 1, name: "list_files", server_name: "filesystem-safe", server_id: "filesystem-safe", description: "List directory contents", risk_level: "low", requires_approval: false },
  { id: 2, name: "read_file", server_name: "filesystem-safe", server_id: "filesystem-safe", description: "Read file contents", risk_level: "low", requires_approval: false },
  { id: 3, name: "write_file", server_name: "filesystem-safe", server_id: "filesystem-safe", description: "Write content to file", risk_level: "medium", requires_approval: false },
  { id: 4, name: "get_transcript", server_name: "youtube-transcript", server_id: "youtube-transcript", description: "Get YouTube transcript", risk_level: "low", requires_approval: false },
  { id: 5, name: "create_pull_request", server_name: "github-tools", server_id: "github-tools", description: "Create PR on GitHub", risk_level: "high", requires_approval: true },
  { id: 6, name: "search_web", server_name: "web-research", server_id: "web-research", description: "Search the web", risk_level: "low", requires_approval: false },
  { id: 7, name: "restart_server", server_name: "docker-control", server_id: "docker-control", description: "Restart MCP server container", risk_level: "high", requires_approval: true },
  { id: 8, name: "inspect_video_file", server_name: "game-clipper-tools", server_id: "game-clipper-tools", description: "Inspect video file properties", risk_level: "low", requires_approval: false },
  { id: 9, name: "create_project_plan", server_name: "stealtho-project-tools", server_id: "stealtho-project-tools", description: "Create project plan", risk_level: "low", requires_approval: false },
  { id: 10, name: "summarize_video", server_name: "youtube-transcript", server_id: "youtube-transcript", description: "Summarize video content", risk_level: "low", requires_approval: false },
];

export default function ToolRegistry() {
  const [search, setSearch] = useState("");
  const [serverFilter, setServerFilter] = useState("all");
  const [riskFilter, setRiskFilter] = useState("all");
  const [tools, setTools] = useState<ToolEntry[]>(mockFallback);
  const [servers, setServers] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${BASE_URL}/tools?limit=500`)
      .then((r) => r.json())
      .then((data) => {
        if (data?.entries?.length) {
          setTools(data.entries);
          const unique = [...new Set(data.entries.map((t: any) => t.server_name))] as string[];
          setServers(unique);
        }
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const riskLevels = ["all", "low", "medium", "high"];

  const filtered = tools.filter((t) => {
    if (serverFilter !== "all" && t.server_id !== serverFilter && t.server_name !== serverFilter) return false;
    if (riskFilter !== "all" && t.risk_level !== riskFilter) return false;
    if (search && !t.name.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">Tool Registry</h1>
        <span className="text-xs text-stealtho-gray-light">
          {loading ? "Loading..." : `${filtered.length} of ${tools.length} tools`}
        </span>
      </div>

      <div className="flex flex-wrap items-center gap-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            placeholder="Search tools..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-md border border-stealtho-border bg-stealtho-surface py-2 pl-10 pr-3 text-sm text-gray-200 placeholder-gray-500 outline-none focus:border-stealtho-cyan/50 focus:ring-1 focus:ring-stealtho-cyan/30"
          />
        </div>
        <div className="flex items-center gap-2">
          <Filter className="h-3.5 w-3.5 text-stealtho-gray-light" />
          <select
            value={serverFilter}
            onChange={(e) => setServerFilter(e.target.value)}
            className="rounded-md border border-stealtho-border bg-stealtho-surface px-3 py-1.5 text-xs text-gray-300 outline-none focus:border-stealtho-cyan/50"
          >
            <option value="all">All Servers</option>
            {servers.map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>
        <div className="flex gap-1">
          {riskLevels.map((r) => (
            <button
              key={r}
              onClick={() => setRiskFilter(r)}
              className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                riskFilter === r
                  ? "bg-stealtho-cyan/20 text-stealtho-cyan ring-1 ring-stealtho-cyan/30"
                  : "bg-stealtho-surface text-gray-400 hover:bg-stealtho-blue/20"
              }`}
            >
              {r.charAt(0).toUpperCase() + r.slice(1)}
            </button>
          ))}
        </div>
      </div>

      <div className="rounded-lg border border-stealtho-border bg-stealtho-surface overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-stealtho-border bg-stealtho-darker">
                <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-stealtho-gray-light">Tool Name</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-stealtho-gray-light">Server</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-stealtho-gray-light">Description</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-stealtho-gray-light">Risk</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-stealtho-gray-light">Approval</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-stealtho-gray-light">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-stealtho-border">
              {filtered.map((tool) => (
                <tr key={tool.id || `${tool.server_id}-${tool.name}`} className="hover:bg-stealtho-blue/10 transition">
                  <td className="px-4 py-3 font-mono text-xs font-medium text-stealtho-cyan">{tool.name}</td>
                  <td className="px-4 py-3 text-xs text-gray-400">{tool.server_name}</td>
                  <td className="px-4 py-3 text-xs text-gray-300 max-w-xs truncate">{tool.description}</td>
                  <td className="px-4 py-3"><StatusBadge status={tool.risk_level} size="sm" /></td>
                  <td className="px-4 py-3">
                    {tool.requires_approval ? (
                      <span className="text-xs text-stealtho-amber">Required</span>
                    ) : (
                      <span className="text-xs text-stealtho-green">None</span>
                    )}
                  </td>
                  <td className="px-4 py-3">
                    <button className="inline-flex items-center gap-1 rounded border border-stealtho-cyan/30 px-2 py-1 text-[10px] font-medium text-stealtho-cyan transition hover:bg-stealtho-cyan/10">
                      <Play className="h-2.5 w-2.5" /> Test
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {filtered.length === 0 && (
          <div className="py-8 text-center text-sm text-stealtho-gray-light">No tools match filters</div>
        )}
      </div>
    </div>
  );
}
