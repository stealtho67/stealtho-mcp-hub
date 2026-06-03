import { useLocation } from "react-router-dom";
import { Bell, Terminal, User } from "lucide-react";
import { useDashboard } from "@/hooks/useApi";

const pageTitles: Record<string, string> = {
  "/": "Mission Control",
  "/agents": "Agents",
  "/servers": "MCP Servers",
  "/tasks": "Task Board",
  "/workflows": "Workflows",
  "/map": "Hub-and-Spoke Map",
  "/logs": "Logs",
  "/approvals": "Approvals",
  "/reports": "Reports",
  "/tools": "Tool Registry",
  "/settings": "Settings",
};

export default function TopBar() {
  const location = useLocation();
  const title = pageTitles[location.pathname] || "Command Center";
  const { data: dashData } = useDashboard();
  const isHealthy = dashData?.system_health !== "degraded";

  return (
    <header className="flex h-14 items-center justify-between border-b border-stealtho-border bg-stealtho-darker px-6">
      <div className="flex items-center gap-3">
        <h2 className="text-lg font-semibold text-white">{title}</h2>
      </div>

      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2">
          <span className={`h-2 w-2 rounded-full ${isHealthy ? "bg-stealtho-green animate-pulse" : "bg-stealtho-red"} ${isHealthy ? "" : "animate-pulse"}`} />
          <span className={`text-xs ${isHealthy ? "text-stealtho-green" : "text-stealtho-red"}`}>
            {isHealthy ? "All Systems Nominal" : "Degraded"}
          </span>
        </div>

        <button className="relative rounded-md p-1.5 text-stealtho-gray-light transition hover:bg-stealtho-blue/20 hover:text-gray-200">
          <Bell className="h-4 w-4" />
          <span className="absolute -right-0.5 -top-0.5 flex h-3.5 w-3.5 items-center justify-center rounded-full bg-stealtho-red text-[8px] font-bold text-white">
            3
          </span>
        </button>

        <button className="rounded-md p-1.5 text-stealtho-gray-light transition hover:bg-stealtho-blue/20 hover:text-gray-200">
          <Terminal className="h-4 w-4" />
        </button>

        <div className="flex items-center gap-2 border-l border-stealtho-border pl-4">
          <div className="flex h-7 w-7 items-center justify-center rounded-full bg-stealtho-blue text-xs font-medium text-stealtho-cyan">
            <User className="h-3.5 w-3.5" />
          </div>
          <span className="text-sm text-gray-300">Admin</span>
        </div>
      </div>
    </header>
  );
}
