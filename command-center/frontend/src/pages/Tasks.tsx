import { useState } from "react";
import { Plus, X, Clock, User, FolderOpen, FileText } from "lucide-react";
import TaskCard from "@/components/TaskCard";
import StatusBadge from "@/components/StatusBadge";
import { useTasks } from "@/hooks/useApi";
import { mockTasks } from "@/lib/mockData";
import { formatDate } from "@/lib/utils";
import type { Task } from "@/types";

const BASE_URL = import.meta.env.VITE_API_URL || "/api";

const columns = [
  { key: "backlog", label: "Backlog", color: "border-t-stealtho-gray-light" },
  { key: "ready", label: "Ready", color: "border-t-stealtho-blue-light" },
  { key: "in_progress", label: "In Progress", color: "border-t-stealtho-cyan" },
  { key: "blocked", label: "Blocked", color: "border-t-stealtho-red" },
  { key: "done", label: "Done", color: "border-t-stealtho-green" },
  { key: "failed", label: "Failed", color: "border-t-stealtho-red" },
];

export default function Tasks() {
  const [selectedTask, setSelectedTask] = useState<Task | null>(null);
  const [showNewTask, setShowNewTask] = useState(false);
  const [newTitle, setNewTitle] = useState("");
  const [newDesc, setNewDesc] = useState("");
  const [newPriority, setNewPriority] = useState("medium");
  const [newProject, setNewProject] = useState("");
  const [creating, setCreating] = useState(false);
  const { data: apiTasks, refetch } = useTasks();

  const tasks: Task[] = (apiTasks ?? mockTasks).map((t: any) => ({
    id: t.id,
    title: t.title,
    description: t.description || "",
    status: t.status || "backlog",
    priority: t.priority || "medium",
    agent: t.agent_id || t.agent || "",
    project: t.project || "",
    createdAt: t.created_at || t.createdAt || new Date().toISOString(),
    toolsUsed: t.toolsUsed || [],
    filesTouched: t.filesTouched || [],
    output: t.output || t.logs || "",
    logsLink: t.logsLink || "",
  }));

  const handleCreateTask = async () => {
    if (!newTitle.trim()) return;
    setCreating(true);
    try {
      await fetch(`${BASE_URL}/tasks`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: newTitle,
          description: newDesc,
          priority: newPriority,
          project: newProject,
          status: "backlog",
        }),
      });
      refetch();
      setShowNewTask(false);
      setNewTitle("");
      setNewDesc("");
      setNewPriority("medium");
      setNewProject("");
    } catch {}
    setCreating(false);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">Task Board</h1>
        <button
          onClick={() => setShowNewTask(true)}
          className="inline-flex items-center gap-2 rounded-md bg-stealtho-cyan/20 px-4 py-2 text-sm font-medium text-stealtho-cyan transition hover:bg-stealtho-cyan/30"
        >
          <Plus className="h-4 w-4" />
          New Task
        </button>
      </div>

      <div className="grid grid-cols-1 gap-4 overflow-x-auto md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
        {columns.map((col) => {
          const columnTasks = tasks.filter((t: Task) => t.status === col.key);
          return (
            <div
              key={col.key}
              className={`rounded-lg border border-stealtho-border border-t-4 bg-stealtho-surface ${col.color}`}
            >
              <div className="flex items-center justify-between border-b border-stealtho-border px-3 py-2">
                <h3 className="text-xs font-semibold uppercase tracking-wider text-stealtho-gray-light">
                  {col.label}
                </h3>
                <span className="rounded-full bg-stealtho-blue/30 px-2 py-0.5 text-[10px] font-medium text-stealtho-cyan">
                  {columnTasks.length}
                </span>
              </div>
              <div className="space-y-2 p-2">
                {columnTasks.map((task: Task) => (
                  <TaskCard
                    key={task.id}
                    task={task}
                    onClick={() => setSelectedTask(task)}
                  />
                ))}
                {columnTasks.length === 0 && (
                  <p className="py-4 text-center text-xs text-stealtho-gray-light">No tasks</p>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {showNewTask && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60">
          <div className="mx-4 w-full max-w-lg rounded-lg border border-stealtho-border bg-stealtho-surface p-6 shadow-2xl">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-lg font-semibold">New Task</h2>
              <button onClick={() => setShowNewTask(false)} className="rounded p-1 text-gray-400 hover:bg-stealtho-blue/20 hover:text-white">
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="space-y-4">
              <div>
                <label className="mb-1 block text-xs font-medium text-stealtho-gray-light">Title</label>
                <input type="text" value={newTitle} onChange={(e) => setNewTitle(e.target.value)}
                  className="w-full rounded-md border border-stealtho-border bg-stealtho-darker px-3 py-2 text-sm text-gray-200 outline-none focus:border-stealtho-cyan/50"
                  placeholder="What needs to be done?" />
              </div>
              <div>
                <label className="mb-1 block text-xs font-medium text-stealtho-gray-light">Description</label>
                <textarea rows={3} value={newDesc} onChange={(e) => setNewDesc(e.target.value)}
                  className="w-full rounded-md border border-stealtho-border bg-stealtho-darker px-3 py-2 text-sm text-gray-200 outline-none focus:border-stealtho-cyan/50"
                  placeholder="Task details..." />
              </div>
              <div className="flex gap-4">
                <div className="flex-1">
                  <label className="mb-1 block text-xs font-medium text-stealtho-gray-light">Priority</label>
                  <select value={newPriority} onChange={(e) => setNewPriority(e.target.value)}
                    className="w-full rounded-md border border-stealtho-border bg-stealtho-darker px-3 py-2 text-sm text-gray-200 outline-none focus:border-stealtho-cyan/50">
                    <option value="low">Low</option>
                    <option value="medium">Medium</option>
                    <option value="high">High</option>
                    <option value="critical">Critical</option>
                  </select>
                </div>
                <div className="flex-1">
                  <label className="mb-1 block text-xs font-medium text-stealtho-gray-light">Project</label>
                  <input type="text" value={newProject} onChange={(e) => setNewProject(e.target.value)}
                    className="w-full rounded-md border border-stealtho-border bg-stealtho-darker px-3 py-2 text-sm text-gray-200 outline-none focus:border-stealtho-cyan/50"
                    placeholder="Project name" />
                </div>
              </div>
              <div className="flex justify-end gap-2">
                <button onClick={() => setShowNewTask(false)}
                  className="rounded-md border border-stealtho-border px-4 py-2 text-sm text-gray-300 hover:bg-stealtho-blue/20">
                  Cancel
                </button>
                <button onClick={handleCreateTask} disabled={!newTitle.trim() || creating}
                  className="rounded-md bg-stealtho-cyan/20 px-4 py-2 text-sm font-medium text-stealtho-cyan hover:bg-stealtho-cyan/30 disabled:opacity-50">
                  {creating ? "Creating..." : "Create Task"}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {selectedTask && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60">
          <div className="mx-4 max-h-[80vh] w-full max-w-xl overflow-y-auto rounded-lg border border-stealtho-border bg-stealtho-surface p-6 shadow-2xl">
            <div className="mb-4 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <StatusBadge status={selectedTask.priority} />
                <h2 className="text-lg font-semibold">{selectedTask.title}</h2>
              </div>
              <button onClick={() => setSelectedTask(null)} className="rounded p-1 text-gray-400 hover:bg-stealtho-blue/20 hover:text-white">
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="space-y-4">
              <p className="text-sm text-gray-300">{selectedTask.description}</p>
              <div className="flex flex-wrap gap-4 text-xs text-stealtho-gray-light">
                {selectedTask.agent && <span className="flex items-center gap-1"><User className="h-3 w-3" />Agent: {selectedTask.agent}</span>}
                {selectedTask.project && <span className="flex items-center gap-1"><FolderOpen className="h-3 w-3" />Project: {selectedTask.project}</span>}
                <span className="flex items-center gap-1"><Clock className="h-3 w-3" />Created: {formatDate(selectedTask.createdAt)}</span>
                <StatusBadge status={selectedTask.status} />
              </div>
              {selectedTask.toolsUsed && selectedTask.toolsUsed.length > 0 && (
                <div>
                  <h3 className="mb-1 text-xs font-semibold uppercase tracking-wider text-stealtho-gray-light">Tools Used</h3>
                  <div className="flex flex-wrap gap-1.5">
                    {selectedTask.toolsUsed.map((tool) => (
                      <span key={tool} className="rounded-md bg-stealtho-blue/30 px-2 py-0.5 text-xs font-medium text-stealtho-cyan">{tool}</span>
                    ))}
                  </div>
                </div>
              )}
              {selectedTask.filesTouched && selectedTask.filesTouched.length > 0 && (
                <div>
                  <h3 className="mb-1 text-xs font-semibold uppercase tracking-wider text-stealtho-gray-light">Files Changed</h3>
                  <div className="space-y-1">
                    {selectedTask.filesTouched.map((file) => (
                      <div key={file} className="flex items-center gap-1 text-xs text-gray-400"><FileText className="h-3 w-3" />{file}</div>
                    ))}
                  </div>
                </div>
              )}
              {selectedTask.output && (
                <div>
                  <h3 className="mb-1 text-xs font-semibold uppercase tracking-wider text-stealtho-gray-light">Output</h3>
                  <pre className="max-h-32 overflow-y-auto rounded-md bg-stealtho-darker p-2 text-xs text-gray-400">{selectedTask.output}</pre>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
