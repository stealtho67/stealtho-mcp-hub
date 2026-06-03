import { useState, useEffect } from "react";
import { Play, ChevronDown, ChevronUp, Clock, CheckCircle2, AlertCircle, X } from "lucide-react";
import StatusBadge from "@/components/StatusBadge";
import { mockWorkflows, mockActiveWorkflows } from "@/lib/mockData";
import { formatDate } from "@/lib/utils";

const BASE_URL = import.meta.env.VITE_API_URL || "/api";

export default function Workflows() {
  const [expandedWf, setExpandedWf] = useState<string | null>(null);
  const [showStartForm, setShowStartForm] = useState(false);
  const [selectedTemplate, setSelectedTemplate] = useState("");
  const [templates, setTemplates] = useState<any[]>(mockWorkflows);
  const [activeWorkflows, setActiveWorkflows] = useState<any[]>(mockActiveWorkflows);
  const [launching, setLaunching] = useState(false);

  useEffect(() => {
    fetch(`${BASE_URL}/workflows/templates`)
      .then((r) => r.json())
      .then((data) => { if (data?.length) setTemplates(data); })
      .catch(() => {});
    fetch(`${BASE_URL}/workflows`)
      .then((r) => r.json())
      .then((data) => { if (data?.length) setActiveWorkflows(data.filter((w: any) => w.status === "running" || w.status === "in_progress")); })
      .catch(() => {});
  }, []);

  const handleLaunch = async () => {
    if (!selectedTemplate) return;
    setLaunching(true);
    try {
      const tmpl = templates.find((t: any) => t.id === selectedTemplate);
      if (tmpl) {
        await fetch(`${BASE_URL}/workflows`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            name: tmpl.name,
            description: tmpl.description,
            steps: tmpl.steps,
            status: "running",
          }),
        });
      }
      setShowStartForm(false);
      setSelectedTemplate("");
    } catch {}
    setLaunching(false);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">Workflows</h1>
        <button
          onClick={() => setShowStartForm(true)}
          className="inline-flex items-center gap-2 rounded-md bg-stealtho-cyan/20 px-4 py-2 text-sm font-medium text-stealtho-cyan transition hover:bg-stealtho-cyan/30"
        >
          <Play className="h-4 w-4" />
          Start Workflow
        </button>
      </div>

      {activeWorkflows.length > 0 && (
        <div>
          <h2 className="mb-3 text-sm font-semibold uppercase tracking-wider text-stealtho-gray-light">
            Active Workflows
          </h2>
          <div className="space-y-3">
            {activeWorkflows.map((wf: any) => (
              <ActiveWorkflowCard key={wf.id} workflow={wf} />
            ))}
          </div>
        </div>
      )}

      <div>
        <h2 className="mb-3 text-sm font-semibold uppercase tracking-wider text-stealtho-gray-light">
          Workflow Templates
        </h2>
        <div className="space-y-2">
          {templates.map((wf: any) => (
            <div
              key={wf.id}
              className="rounded-lg border border-stealtho-border bg-stealtho-surface"
            >
              <button
                onClick={() => setExpandedWf(expandedWf === wf.id ? null : wf.id)}
                className="flex w-full items-center justify-between p-4 text-left"
              >
                <div>
                  <h3 className="font-medium text-white">{wf.name}</h3>
                  <p className="mt-0.5 text-xs text-stealtho-gray-light">{wf.description}</p>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-xs text-stealtho-gray-light">{wf.steps?.length || 0} steps</span>
                  {expandedWf === wf.id ? (
                    <ChevronUp className="h-4 w-4 text-gray-400" />
                  ) : (
                    <ChevronDown className="h-4 w-4 text-gray-400" />
                  )}
                </div>
              </button>
              {expandedWf === wf.id && (
                <div className="border-t border-stealtho-border px-4 py-3">
                  <div className="space-y-2">
                    {(wf.steps || []).map((step: any, i: number) => (
                      <div key={i} className="flex items-start gap-3 text-sm">
                        <div className="flex h-6 w-6 flex-shrink-0 items-center justify-center rounded-full bg-stealtho-blue text-xs font-medium text-stealtho-cyan">
                          {i + 1}
                        </div>
                        <div>
                          <p className="font-medium text-gray-200">{step.name}</p>
                          <p className="text-xs text-stealtho-gray-light">{step.description}</p>
                          {step.agent_id && (
                            <p className="text-xs text-stealtho-cyan">Agent: {step.agent_id}</p>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {showStartForm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60">
          <div className="mx-4 w-full max-w-lg rounded-lg border border-stealtho-border bg-stealtho-surface p-6 shadow-2xl">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-lg font-semibold">Start Workflow</h2>
              <button onClick={() => setShowStartForm(false)} className="rounded p-1 text-gray-400 hover:bg-stealtho-blue/20 hover:text-white">
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="space-y-4">
              <div>
                <label className="mb-1 block text-xs font-medium text-stealtho-gray-light">Template</label>
                <select
                  value={selectedTemplate}
                  onChange={(e) => setSelectedTemplate(e.target.value)}
                  className="w-full rounded-md border border-stealtho-border bg-stealtho-darker px-3 py-2 text-sm text-gray-200 outline-none focus:border-stealtho-cyan/50"
                >
                  <option value="">Select a workflow...</option>
                  {templates.map((wf: any) => (
                    <option key={wf.id} value={wf.id}>{wf.name}</option>
                  ))}
                </select>
              </div>
              {selectedTemplate && (
                <div className="rounded-md bg-stealtho-blue/20 p-3">
                  <p className="text-xs text-stealtho-cyan font-medium mb-1">Steps to execute:</p>
                  <ol className="list-decimal list-inside space-y-1">
                    {(templates.find((t: any) => t.id === selectedTemplate)?.steps || []).map((s: any, i: number) => (
                      <li key={i} className="text-xs text-gray-400">{s.name} <span className="text-stealtho-cyan">({s.agent_id})</span></li>
                    ))}
                  </ol>
                </div>
              )}
              <div className="flex justify-end gap-2">
                <button
                  onClick={() => setShowStartForm(false)}
                  className="rounded-md border border-stealtho-border px-4 py-2 text-sm text-gray-300 hover:bg-stealtho-blue/20"
                >
                  Cancel
                </button>
                <button
                  onClick={handleLaunch}
                  disabled={!selectedTemplate || launching}
                  className="rounded-md bg-stealtho-cyan/20 px-4 py-2 text-sm font-medium text-stealtho-cyan hover:bg-stealtho-cyan/30 disabled:opacity-50"
                >
                  {launching ? "Launching..." : "Launch"}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function ActiveWorkflowCard({ workflow }: { workflow: any }) {
  const steps = workflow.steps || [];
  const completedSteps = steps.filter((s: any) => s.status === "completed").length;
  const totalSteps = steps.length;
  const progress = totalSteps > 0 ? Math.round((completedSteps / totalSteps) * 100) : 0;

  return (
    <div className="rounded-lg border border-stealtho-border bg-stealtho-surface p-4">
      <div className="mb-2 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <StatusBadge status={workflow.status || "in_progress"} />
          <h3 className="font-medium text-white">{workflow.name}</h3>
        </div>
        {workflow.created_at && (
          <span className="flex items-center gap-1 text-xs text-stealtho-gray-light">
            <Clock className="h-3 w-3" />
            {formatDate(workflow.created_at)}
          </span>
        )}
      </div>

      <div className="mb-2">
        <div className="flex items-center justify-between text-xs text-stealtho-gray-light">
          <span>{completedSteps}/{totalSteps} steps</span>
          <span>{progress}%</span>
        </div>
        <div className="mt-1 h-2 overflow-hidden rounded-full bg-stealtho-darker">
          <div
            className="h-full rounded-full bg-stealtho-cyan transition-all duration-500"
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      <div className="flex flex-wrap gap-1.5">
        {steps.map((step: any, i: number) => (
          <div
            key={i}
            className={`flex items-center gap-1 rounded px-2 py-0.5 text-[10px] ${
              step.status === "completed"
                ? "bg-stealtho-green/20 text-stealtho-green"
                : step.status === "in_progress"
                  ? "bg-stealtho-cyan/20 text-stealtho-cyan"
                  : step.status === "failed"
                    ? "bg-stealtho-red/20 text-stealtho-red"
                    : "bg-stealtho-blue/20 text-stealtho-gray-light"
            }`}
          >
            {step.status === "completed" && <CheckCircle2 className="h-2.5 w-2.5" />}
            {step.status === "in_progress" && <Clock className="h-2.5 w-2.5" />}
            {step.status === "failed" && <AlertCircle className="h-2.5 w-2.5" />}
            {step.name}
          </div>
        ))}
      </div>
    </div>
  );
}
