import { cn } from "@/lib/utils";

const statusStyles: Record<string, string> = {
  online: "bg-stealtho-green/20 text-stealtho-green border-stealtho-green/30",
  healthy: "bg-stealtho-green/20 text-stealtho-green border-stealtho-green/30",
  green: "bg-stealtho-green/20 text-stealtho-green border-stealtho-green/30",
  active: "bg-stealtho-green/20 text-stealtho-green border-stealtho-green/30",
  done: "bg-stealtho-green/20 text-stealtho-green border-stealtho-green/30",
  working: "bg-stealtho-cyan/20 text-stealtho-cyan border-stealtho-cyan/30",
  busy: "bg-stealtho-cyan/20 text-stealtho-cyan border-stealtho-cyan/30",
  blue: "bg-stealtho-cyan/20 text-stealtho-cyan border-stealtho-cyan/30",
  in_progress: "bg-stealtho-cyan/20 text-stealtho-cyan border-stealtho-cyan/30",
  pending: "bg-stealtho-amber/20 text-stealtho-amber border-stealtho-amber/30",
  waiting: "bg-stealtho-amber/20 text-stealtho-amber border-stealtho-amber/30",
  yellow: "bg-stealtho-amber/20 text-stealtho-amber border-stealtho-amber/30",
  degraded: "bg-stealtho-amber/20 text-stealtho-amber border-stealtho-amber/30",
  warn: "bg-stealtho-amber/20 text-stealtho-amber border-stealtho-amber/30",
  error: "bg-stealtho-red/20 text-stealtho-red border-stealtho-red/30",
  failed: "bg-stealtho-red/20 text-stealtho-red border-stealtho-red/30",
  critical: "bg-stealtho-red/20 text-stealtho-red border-stealtho-red/30",
  blocked: "bg-stealtho-red/20 text-stealtho-red border-stealtho-red/30",
  red: "bg-stealtho-red/20 text-stealtho-red border-stealtho-red/30",
  offline: "bg-stealtho-gray/20 text-stealtho-gray-light border-stealtho-gray/30",
  idle: "bg-stealtho-gray/20 text-stealtho-gray-light border-stealtho-gray/30",
  gray: "bg-stealtho-gray/20 text-stealtho-gray-light border-stealtho-gray/30",
  backlog: "bg-stealtho-gray/20 text-stealtho-gray-light border-stealtho-gray/30",
  ready: "bg-stealtho-blue-light/20 text-stealtho-blue-light border-stealtho-blue-light/30",
  info: "bg-stealtho-cyan/20 text-stealtho-cyan border-stealtho-cyan/30",
  low: "bg-stealtho-green/20 text-stealtho-green border-stealtho-green/30",
  medium: "bg-stealtho-amber/20 text-stealtho-amber border-stealtho-amber/30",
  high: "bg-stealtho-red/20 text-stealtho-red border-stealtho-red/30",
};

export default function StatusBadge({
  status,
  size = "md",
}: {
  status: string;
  size?: "sm" | "md" | "lg";
}) {
  const sizeClasses = {
    sm: "px-1.5 py-0.5 text-[10px]",
    md: "px-2 py-0.5 text-xs",
    lg: "px-3 py-1 text-sm",
  };

  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full border font-medium",
        statusStyles[status] || "bg-gray-500/20 text-gray-400 border-gray-500/30",
        sizeClasses[size]
      )}
    >
      <span
        className={cn(
          "mr-1 h-1.5 w-1.5 rounded-full",
          status === "online" || status === "healthy" || status === "done" || status === "active" || status === "green"
            ? "bg-stealtho-green"
            : status === "working" || status === "busy" || status === "in_progress" || status === "info" || status === "blue"
              ? "bg-stealtho-cyan"
              : status === "pending" || status === "waiting" || status === "degraded" || status === "warn" || status === "medium" || status === "yellow"
                ? "bg-stealtho-amber"
                : status === "error" || status === "failed" || status === "blocked" || status === "critical" || status === "high" || status === "red"
                  ? "bg-stealtho-red"
                  : "bg-stealtho-gray-light"
        )}
      />
      {status.replace(/_/g, " ")}
    </span>
  );
}
