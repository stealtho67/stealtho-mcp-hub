import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  Users,
  Server,
  ListChecks,
  Workflow,
  FileText,
  CheckCircle2,
  Settings,
  ChevronLeft,
  ChevronRight,
  Network,
  BookOpen,
  Wrench,
} from "lucide-react";
import { cn } from "@/lib/utils";

const navItems = [
  { to: "/", label: "Home", icon: LayoutDashboard },
  { to: "/agents", label: "Agents", icon: Users },
  { to: "/servers", label: "Servers", icon: Server },
  { to: "/tasks", label: "Tasks", icon: ListChecks },
  { to: "/workflows", label: "Workflows", icon: Workflow },
  { to: "/map", label: "Map", icon: Network },
  { to: "/logs", label: "Logs", icon: FileText },
  { to: "/approvals", label: "Approvals", icon: CheckCircle2 },
  { to: "/reports", label: "Reports", icon: BookOpen },
  { to: "/tools", label: "Tools", icon: Wrench },
  { to: "/settings", label: "Settings", icon: Settings },
];

export default function Sidebar({
  collapsed,
  onToggle,
}: {
  collapsed: boolean;
  onToggle: () => void;
}) {
  return (
    <aside
      className={cn(
        "flex flex-col border-r border-stealtho-border bg-stealtho-darker transition-all duration-300",
        collapsed ? "w-16" : "w-56"
      )}
    >
      <div className="flex h-14 items-center border-b border-stealtho-border px-3">
        {!collapsed && (
          <div className="flex items-center gap-2">
            <div className="flex h-7 w-7 items-center justify-center rounded bg-stealtho-cyan/20 text-xs font-bold text-stealtho-cyan">
              S
            </div>
            <span className="text-sm font-bold tracking-tight text-white">StealthO</span>
          </div>
        )}
        {collapsed && (
          <div className="mx-auto flex h-7 w-7 items-center justify-center rounded bg-stealtho-cyan/20 text-xs font-bold text-stealtho-cyan">
            S
          </div>
        )}
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto px-2 py-3">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === "/"}
            className={({ isActive }) =>
              cn(
                "flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition",
                isActive
                  ? "bg-stealtho-cyan/15 text-stealtho-cyan"
                  : "text-stealtho-gray-light hover:bg-stealtho-blue/20 hover:text-gray-200",
                collapsed && "justify-center px-2"
              )
            }
            title={item.label}
          >
            <item.icon className="h-4 w-4 flex-shrink-0" />
            {!collapsed && <span>{item.label}</span>}
          </NavLink>
        ))}
      </nav>

      <div className="border-t border-stealtho-border p-2">
        <button
          onClick={onToggle}
          className="flex w-full items-center justify-center rounded-md px-3 py-2 text-stealtho-gray-light hover:bg-stealtho-blue/20 hover:text-gray-200"
        >
          {collapsed ? (
            <ChevronRight className="h-4 w-4" />
          ) : (
            <ChevronLeft className="h-4 w-4" />
          )}
        </button>
      </div>
    </aside>
  );
}
