import { useState } from "react";
import { X } from "lucide-react";
import StatusBadge from "@/components/StatusBadge";
import { useAgents, useServers } from "@/hooks/useApi";
import { mockAgents, mockServers } from "@/lib/mockData";

type MapNode = {
  id: string;
  name: string;
  type: "hub" | "agent" | "server";
  status: string;
  x: number;
  y: number;
};

export default function Map() {
  const [selectedNode, setSelectedNode] = useState<MapNode | null>(null);
  const { data: apiAgents } = useAgents();
  const { data: apiServers } = useServers();

  const agents = (apiAgents ?? mockAgents) as any[];
  const servers = (apiServers ?? mockServers) as any[];

  const hubNode: MapNode = {
    id: "hub",
    name: "OpenCode",
    type: "hub",
    status: "online",
    x: 50,
    y: 50,
  };

  const agentNodes: MapNode[] = agents.map((a: any, i: number) => {
    const angle = (i / Math.max(agents.length, 1)) * 2 * Math.PI - Math.PI / 2;
    const radius = 30;
    return {
      id: a.id || `agent-${i}`,
      name: a.display_name || a.name || a.id,
      type: "agent" as const,
      status: a.status || "idle",
      x: 50 + radius * 0.8 * Math.cos(angle),
      y: 50 + radius * 0.8 * Math.sin(angle),
    };
  });

  const serverNodes: MapNode[] = servers.map((s: any, i: number) => {
    const angle = (i / Math.max(servers.length, 1)) * 2 * Math.PI - Math.PI / 2;
    const radius = 38;
    return {
      id: s.id || `server-${i}`,
      name: s.name || s.id,
      type: "server" as const,
      status: s.status === "healthy" || s.health === "healthy" ? "online"
        : s.status === "degraded" || s.health === "degraded" ? "pending"
        : s.status === "error" || s.health === "error" ? "error"
        : s.status === "running" ? "online"
        : "idle",
      x: 50 + radius * Math.cos(angle),
      y: 50 + radius * Math.sin(angle),
    };
  });

  const selectedDetails = selectedNode
    ? selectedNode.type === "hub"
      ? agents.find((a: any) => a.name === "OpenCode")
      : selectedNode.type === "agent"
        ? agents.find((a: any) => a.id === selectedNode.id)
        : servers.find((s: any) => s.id === selectedNode.id)
    : null;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">Hub-and-Spoke Map</h1>
        <div className="flex items-center gap-3 text-xs text-stealtho-gray-light">
          <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-full bg-stealtho-cyan" /> Hub</span>
          <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-full bg-stealtho-green" /> Agent</span>
          <span className="flex items-center gap-1"><span className="h-2 w-2 rounded-full bg-stealtho-amber" /> Server</span>
        </div>
      </div>

      <div className="relative overflow-hidden rounded-lg border border-stealtho-border bg-stealtho-surface">
        <svg viewBox="0 0 100 100" className="h-full w-full" style={{ minHeight: "500px" }}>
          {/* Spoke connections from hub to agents */}
          {agentNodes.map((node) => (
            <line
              key={`spoke-${node.id}`}
              x1={hubNode.x} y1={hubNode.y}
              x2={node.x} y2={node.y}
              stroke="#2a4a7a" strokeWidth="0.4" strokeDasharray="1,1"
            />
          ))}

          {/* Server ring connections to hub */}
          {serverNodes.map((node) => (
            <line
              key={`ring-${node.id}`}
              x1={hubNode.x} y1={hubNode.y}
              x2={node.x} y2={node.y}
              stroke="#2a4a7a" strokeWidth="0.3" opacity="0.6"
            />
          ))}

          {/* Server ring-to-ring connections */}
          {serverNodes.map((node, i) => {
            const next = serverNodes[(i + 1) % serverNodes.length];
            return (
              <line
                key={`ring-edge-${i}`}
                x1={node.x} y1={node.y}
                x2={next.x} y2={next.y}
                stroke="#1e293b" strokeWidth="0.5"
              />
            );
          })}

          {/* Hub node */}
          <g onClick={() => setSelectedNode(hubNode)} className="cursor-pointer">
            <circle cx={hubNode.x} cy={hubNode.y} r="6" fill="#0f1829" stroke="#00d4ff" strokeWidth="1" className="animate-pulse-slow" />
            <text x={hubNode.x} y={hubNode.y + 0.5} textAnchor="middle" fill="#00d4ff" fontSize="2" fontWeight="bold">OC</text>
            <text x={hubNode.x} y={hubNode.y + 9} textAnchor="middle" fill="#7a8da8" fontSize="1.8">OpenCode</text>
          </g>

          {/* Agent nodes */}
          {agentNodes.map((node) => (
            <g key={node.id} onClick={() => setSelectedNode(node)} className="cursor-pointer">
              <circle cx={node.x} cy={node.y} r="4" fill="#111827"
                stroke={node.status === "online" || node.status === "working" ? "#00ff88"
                  : node.status === "idle" ? "#4a5568"
                  : node.status === "waiting" ? "#ffb800"
                  : "#ff3366"}
                strokeWidth="0.8" />
              <circle cx={node.x} cy={node.y} r="1.5"
                fill={node.status === "online" || node.status === "working" ? "#00ff88"
                  : node.status === "idle" ? "#4a5568"
                  : node.status === "waiting" ? "#ffb800"
                  : "#ff3366"}
                opacity="0.8" />
              <text x={node.x} y={node.y + 7} textAnchor="middle" fill="#7a8da8" fontSize="1.5">
                {node.name.length > 10 ? node.name.substring(0, 8) + ".." : node.name}
              </text>
            </g>
          ))}

          {/* Server nodes */}
          {serverNodes.map((node) => (
            <g key={node.id} onClick={() => setSelectedNode(node)} className="cursor-pointer">
              <rect x={node.x - 3.5} y={node.y - 2.5} width="7" height="5" rx="0.8" fill="#111827"
                stroke={node.status === "online" ? "#00ff88" : node.status === "pending" ? "#ffb800" : node.status === "error" ? "#ff3366" : "#4a5568"}
                strokeWidth="0.6" />
              <text x={node.x} y={node.y + 7} textAnchor="middle" fill="#7a8da8" fontSize="1.2">
                {node.name.length > 10 ? node.name.substring(0, 8) + ".." : node.name}
              </text>
            </g>
          ))}
        </svg>

        {/* Legend */}
        <div className="absolute bottom-3 left-3 rounded-md border border-stealtho-border bg-stealtho-darker/90 p-3 text-xs">
          <p className="mb-1.5 font-semibold text-stealtho-gray-light">Legend</p>
          <div className="space-y-1">
            <div className="flex items-center gap-2"><span className="h-2 w-2 rounded-full bg-stealtho-cyan" /><span className="text-gray-400">Hub</span></div>
            <div className="flex items-center gap-2"><span className="h-2 w-2 rounded-full bg-stealtho-green" /><span className="text-gray-400">Online</span></div>
            <div className="flex items-center gap-2"><span className="h-2 w-2 rounded-full bg-stealtho-amber" /><span className="text-gray-400">Waiting</span></div>
            <div className="flex items-center gap-2"><span className="h-2 w-2 rounded-full bg-stealtho-red" /><span className="text-gray-400">Error</span></div>
            <div className="flex items-center gap-2"><span className="h-2 w-2 rounded-full bg-stealtho-gray-light" /><span className="text-gray-400">Idle</span></div>
            <div className="flex items-center gap-2"><span className="h-1.5 w-1.5 rounded-sm bg-stealtho-gray-light" /><span className="text-gray-400">Server</span></div>
          </div>
        </div>
      </div>

      {selectedNode && selectedDetails && (
        <div className="rounded-lg border border-stealtho-border bg-stealtho-surface p-4">
          <div className="mb-2 flex items-center justify-between">
            <div className="flex items-center gap-2">
              <h3 className="font-semibold text-white">
                {selectedDetails.name || selectedDetails.display_name || selectedNode.name}
              </h3>
              <StatusBadge status={selectedNode.status} />
            </div>
            <button onClick={() => setSelectedNode(null)} className="rounded p-1 text-gray-400 hover:bg-stealtho-blue/20">
              <X className="h-4 w-4" />
            </button>
          </div>
          {"role" in selectedDetails && selectedDetails.role && (
            <p className="text-xs text-stealtho-gray-light mb-1">Role: {selectedDetails.role}</p>
          )}
          {"description" in selectedDetails && selectedDetails.description && (
            <p className="text-xs text-stealtho-gray-light mb-1">{selectedDetails.description}</p>
          )}
          {"purpose" in selectedDetails && selectedDetails.purpose && (
            <p className="text-xs text-stealtho-gray-light mt-1">{selectedDetails.purpose}</p>
          )}
          {"current_task" in selectedDetails && selectedDetails.current_task && (
            <p className="text-xs text-stealtho-cyan mt-1">Task: {selectedDetails.current_task}</p>
          )}
        </div>
      )}
    </div>
  );
}
