import { useState } from "react";
import { ChevronDown, ChevronUp, RefreshCw, FileText, Play } from "lucide-react";
import type { McpServer } from "@/types";

export default function ServerCard({ server }: { server: McpServer }) {
  const [showTools, setShowTools] = useState(false);

  return (
    <div className="rounded-lg border border-stealtho-border bg-stealtho-surface p-4">
      <div className="mb-3 flex items-start justify-between">
        <div>
          <h3 className="font-semibold text-white">{server.name}</h3>
          <p className="mt-0.5 text-xs text-stealtho-gray-light">{server.description}</p>
        </div>
        <span
          className={`rounded-full px-2.5 py-0.5 text-[10px] font-semibold uppercase tracking-wider ${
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

      <div className="mb-3 flex flex-wrap gap-3 text-xs text-stealtho-gray-light">
        <span>Container: {server.containerStatus}</span>
        <span>Tools: {server.tools.length}</span>
      </div>

      <button
        onClick={() => setShowTools(!showTools)}
        className="mb-2 flex items-center gap-1 text-xs font-medium text-stealtho-cyan hover:text-stealtho-cyan/80"
      >
        {showTools ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />}
        {showTools ? "Hide" : "Show"} {server.tools.length} tools
      </button>

      {showTools && (
        <div className="mb-3 max-h-40 space-y-1 overflow-y-auto rounded-md bg-stealtho-darker p-2">
          {server.tools.map((tool) => (
            <div
              key={tool.name}
              className="flex items-center justify-between rounded px-2 py-1 text-xs hover:bg-stealtho-blue/20"
            >
              <div className="flex items-center gap-2">
                <span className="font-medium text-gray-300">{tool.name}</span>
                <span className="text-stealtho-gray-light">{tool.description}</span>
              </div>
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
          ))}
        </div>
      )}

      <div className="flex gap-2">
        <button className="inline-flex items-center gap-1 rounded border border-stealtho-border px-3 py-1.5 text-xs font-medium text-gray-300 transition hover:bg-stealtho-blue/20">
          <RefreshCw className="h-3 w-3" />
          Restart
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
