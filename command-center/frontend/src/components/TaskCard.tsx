import { Clock, User } from "lucide-react";
import StatusBadge from "@/components/StatusBadge";
import { formatDate } from "@/lib/utils";
import type { Task } from "@/types";

export default function TaskCard({
  task,
  onClick,
}: {
  task: Task;
  onClick: () => void;
}) {
  return (
    <div
      onClick={onClick}
      className="cursor-pointer rounded-md border border-stealtho-border bg-stealtho-darker p-3 transition hover:border-stealtho-cyan/40 hover:bg-stealtho-blue/10"
    >
      <div className="mb-2 flex items-start justify-between gap-2">
        <p className="text-xs font-medium text-gray-200 leading-relaxed line-clamp-2">
          {task.title}
        </p>
        <StatusBadge status={task.priority} size="sm" />
      </div>

      {(task.agent || task.project) && (
        <div className="mb-2 flex flex-wrap gap-2 text-[10px] text-stealtho-gray-light">
          {task.agent && (
            <span className="flex items-center gap-1">
              <User className="h-2.5 w-2.5" />
              {task.agent}
            </span>
          )}
          {task.project && <span>{task.project}</span>}
        </div>
      )}

      <div className="flex items-center gap-1 text-[10px] text-stealtho-gray-light">
        <Clock className="h-2.5 w-2.5" />
        {formatDate(task.createdAt)}
      </div>
    </div>
  );
}
