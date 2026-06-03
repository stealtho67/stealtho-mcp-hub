import { Clock } from "lucide-react";
import StatusBadge from "@/components/StatusBadge";
import { formatDate } from "@/lib/utils";
import type { Agent } from "@/types";

export default function AgentCard({
  agent,
  onClick,
  selected,
}: {
  agent: Agent;
  onClick: () => void;
  selected: boolean;
}) {
  return (
    <div
      onClick={onClick}
      className={`cursor-pointer rounded-lg border bg-stealtho-surface p-4 transition hover:border-stealtho-cyan/50 hover:shadow-md hover:shadow-stealtho-cyan/5 ${
        selected
          ? "border-stealtho-cyan/60 ring-1 ring-stealtho-cyan/30"
          : "border-stealtho-border"
      }`}
    >
      <div className="flex items-start justify-between">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-full bg-stealtho-blue text-sm font-bold text-stealtho-cyan">
            {agent.name.charAt(0)}
          </div>
          <div>
            <h3 className="font-semibold text-white">{agent.name}</h3>
            <p className="text-xs text-stealtho-gray-light">{agent.role}</p>
          </div>
        </div>
        <StatusBadge status={agent.status} />
      </div>

      {agent.currentTask && (
        <div className="mt-3 rounded-md bg-stealtho-blue/15 px-3 py-2">
          <p className="text-xs font-medium text-stealtho-cyan truncate">
            {agent.currentTask.title}
          </p>
          {agent.currentTask.project && (
            <p className="mt-0.5 text-[10px] text-stealtho-gray-light">
              {agent.currentTask.project}
            </p>
          )}
        </div>
      )}

      <div className="mt-3 flex items-center gap-1 text-[10px] text-stealtho-gray-light">
        <Clock className="h-3 w-3" />
        Last active: {formatDate(agent.lastActive)}
      </div>
    </div>
  );
}
