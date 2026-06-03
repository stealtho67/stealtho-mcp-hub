import { useState } from "react";
import { CheckCircle2, XCircle, Clock, FileText } from "lucide-react";
import { useApprovals, useApproveAction } from "@/hooks/useApi";
import { mockApprovals, mockResolvedApprovals } from "@/lib/mockData";
import { formatDate } from "@/lib/utils";
import type { Approval } from "@/types";

export default function Approvals() {
  const [tab, setTab] = useState<"pending" | "history">("pending");
  const { data: apiApprovals, refetch } = useApprovals();
  const approveMutation = useApproveAction();
  const [localApprovals, setLocalApprovals] = useState(mockApprovals);

  const approvals: Approval[] = (apiApprovals ?? localApprovals).map((a: any) => ({
    id: a.id,
    requestedBy: a.requested_by || a.requestedBy,
    action: a.action,
    reason: a.reason,
    riskLevel: a.risk_level || a.riskLevel || "low",
    affectedFiles: a.affected_files || a.affectedFiles || [],
    createdAt: a.created_at || a.createdAt || new Date().toISOString(),
    resolvedAction: a.resolved_action || a.resolvedAction,
  }));

  const handleAction = (id: string, action: "approve" | "deny") => {
    approveMutation.mutate(
      { id, action },
      { onSuccess: () => { refetch(); setLocalApprovals((prev) => prev.filter((a: Approval) => a.id !== id)); } }
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">Approvals</h1>
      </div>

      <div className="flex gap-1 border-b border-stealtho-border">
        <button
          onClick={() => setTab("pending")}
          className={`px-4 py-2 text-sm font-medium transition ${
            tab === "pending"
              ? "border-b-2 border-stealtho-cyan text-stealtho-cyan"
              : "text-stealtho-gray-light hover:text-gray-300"
          }`}
        >
          Pending ({approvals.length})
        </button>
        <button
          onClick={() => setTab("history")}
          className={`px-4 py-2 text-sm font-medium transition ${
            tab === "history"
              ? "border-b-2 border-stealtho-cyan text-stealtho-cyan"
              : "text-stealtho-gray-light hover:text-gray-300"
          }`}
        >
          History
        </button>
      </div>

      {tab === "pending" && (
        <div className="space-y-3">
          {approvals.length === 0 ? (
            <div className="flex flex-col items-center justify-center rounded-lg border border-stealtho-border bg-stealtho-surface py-12">
              <CheckCircle2 className="mb-3 h-12 w-12 text-stealtho-green" />
              <p className="text-sm font-medium text-gray-300">All caught up!</p>
              <p className="text-xs text-stealtho-gray-light">No pending approvals</p>
            </div>
          ) : (
            approvals.map((approval) => (
              <ApprovalCard
                key={approval.id}
                approval={approval}
                onAction={handleAction}
                isMutating={approveMutation.isPending}
              />
            ))
          )}
        </div>
      )}

      {tab === "history" && (
        <div className="space-y-2">
          {mockResolvedApprovals.map((approval) => (
            <div
              key={approval.id}
              className="rounded-lg border border-stealtho-border bg-stealtho-surface p-4 opacity-70"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  {approval.resolvedAction === "approved" ? (
                    <CheckCircle2 className="h-4 w-4 text-stealtho-green" />
                  ) : (
                    <XCircle className="h-4 w-4 text-stealtho-red" />
                  )}
                  <div>
                    <p className="text-sm font-medium text-gray-300">
                      {approval.requestedBy} &rarr; {approval.action}
                    </p>
                    <p className="text-xs text-stealtho-gray-light">
                      {approval.reason} &middot; Resolved {formatDate(approval.createdAt)}
                    </p>
                  </div>
                </div>
                <span
                  className={`text-xs font-medium ${
                    approval.resolvedAction === "approved"
                      ? "text-stealtho-green"
                      : "text-stealtho-red"
                  }`}
                >
                  {approval.resolvedAction === "approved" ? "Approved" : "Denied"}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function ApprovalCard({
  approval,
  onAction,
  isMutating,
}: {
  approval: Approval;
  onAction: (id: string, action: "approve" | "deny") => void;
  isMutating: boolean;
}) {
  const riskColors: Record<string, string> = {
    low: "bg-stealtho-green/20 text-stealtho-green",
    medium: "bg-stealtho-amber/20 text-stealtho-amber",
    high: "bg-stealtho-red/20 text-stealtho-red",
    critical: "bg-red-500/20 text-red-400",
  };

  return (
    <div className="rounded-lg border border-stealtho-border bg-stealtho-surface p-4">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="mb-2 flex items-center gap-2">
            <p className="text-sm font-medium text-gray-200">
              <span className="text-stealtho-cyan">{approval.requestedBy}</span>
              {" requested to "}
              <span className="font-semibold text-white">{approval.action}</span>
            </p>
            <span
              className={`rounded px-1.5 py-0.5 text-[10px] font-medium uppercase ${
                riskColors[approval.riskLevel] || "bg-stealtho-gray/20 text-stealtho-gray-light"
              }`}
            >
              {approval.riskLevel}
            </span>
          </div>
          <p className="mb-2 text-sm text-gray-400">{approval.reason}</p>

          {approval.affectedFiles && approval.affectedFiles.length > 0 && (
            <div className="mb-2 flex flex-wrap gap-1">
              {approval.affectedFiles.map((file) => (
                <span
                  key={file}
                  className="inline-flex items-center gap-1 rounded bg-stealtho-blue/20 px-2 py-0.5 text-[10px] text-stealtho-cyan"
                >
                  <FileText className="h-2.5 w-2.5" />
                  {file}
                </span>
              ))}
            </div>
          )}

          <span className="flex items-center gap-1 text-xs text-stealtho-gray-light">
            <Clock className="h-3 w-3" />
            {formatDate(approval.createdAt)}
          </span>
        </div>

        <div className="ml-4 flex flex-col gap-2">
          <button
            onClick={() => onAction(approval.id, "approve")}
            disabled={isMutating}
            className="inline-flex items-center gap-1 rounded-md bg-stealtho-green/20 px-3 py-1.5 text-xs font-medium text-stealtho-green transition hover:bg-stealtho-green/30 disabled:opacity-50"
          >
            <CheckCircle2 className="h-3.5 w-3.5" />
            Approve
          </button>
          <button
            onClick={() => onAction(approval.id, "deny")}
            disabled={isMutating}
            className="inline-flex items-center gap-1 rounded-md bg-stealtho-red/20 px-3 py-1.5 text-xs font-medium text-stealtho-red transition hover:bg-stealtho-red/30 disabled:opacity-50"
          >
            <XCircle className="h-3.5 w-3.5" />
            Deny
          </button>
        </div>
      </div>
    </div>
  );
}
