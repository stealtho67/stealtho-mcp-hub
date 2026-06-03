import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import type {
  Agent,
  McpServer,
  Task,
  Workflow,
  Event,
  Approval,
  LogEntry,
} from "@/types";

const BASE_URL = import.meta.env.VITE_API_URL || "/api";

async function fetcher<T>(url: string): Promise<T> {
  const res = await fetch(`${BASE_URL}${url}`);
  if (!res.ok) throw new Error(`API error: ${res.status} ${res.statusText}`);
  return res.json();
}

async function poster<T>(url: string, body: unknown): Promise<T> {
  const res = await fetch(`${BASE_URL}${url}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`API error: ${res.status} ${res.statusText}`);
  return res.json();
}

type DashboardResponse = {
  agents: { total: number; active: number; idle: number };
  servers: { total: number; enabled: number };
  tasks: { active: number; total: number };
  approvals: { pending: number };
  workflows: { running: number };
  docker: { status: string; stats?: any };
  recent_events: any[];
  system_health: string;
};

type PaginatedResponse<T> = {
  entries: T[];
  total: number;
  limit: number;
  offset: number;
};

export function useDashboard() {
  return useQuery<DashboardResponse>({
    queryKey: ["dashboard"],
    queryFn: () => fetcher<DashboardResponse>("/dashboard"),
    placeholderData: {
      agents: { total: 5, active: 4, idle: 1 },
      servers: { total: 8, enabled: 8 },
      tasks: { active: 12, total: 14 },
      approvals: { pending: 3 },
      workflows: { running: 2 },
      docker: { status: "available", stats: { total_containers: 0, running: 0, stopped: 0, total_images: 0 } },
      recent_events: [],
      system_health: "healthy",
    },
    staleTime: 15_000,
  });
}

export function useAgents() {
  return useQuery<Agent[]>({
    queryKey: ["agents"],
    queryFn: () => fetcher<Agent[]>("/agents"),
  });
}

export function useAgent(id: string) {
  return useQuery<Agent>({
    queryKey: ["agents", id],
    queryFn: () => fetcher<Agent>(`/agents/${id}`),
    enabled: !!id,
  });
}

export function useServers() {
  return useQuery<McpServer[]>({
    queryKey: ["servers"],
    queryFn: () => fetcher<McpServer[]>("/servers"),
  });
}

export function useTasks() {
  return useQuery<Task[]>({
    queryKey: ["tasks"],
    queryFn: () => fetcher<Task[]>("/tasks"),
  });
}

export function useWorkflows() {
  return useQuery<Workflow[]>({
    queryKey: ["workflows"],
    queryFn: () => fetcher<Workflow[]>("/workflows"),
  });
}

export function useEvents() {
  return useQuery<PaginatedResponse<Event>>({
    queryKey: ["events"],
    queryFn: () => fetcher<PaginatedResponse<Event>>("/events?limit=20"),
    refetchInterval: 10_000,
  });
}

export function useApprovals() {
  return useQuery<Approval[]>({
    queryKey: ["approvals"],
    queryFn: () => fetcher<Approval[]>("/approvals?pending=true"),
  });
}

export function useLogs() {
  return useQuery<PaginatedResponse<LogEntry>>({
    queryKey: ["logs"],
    queryFn: () => fetcher<PaginatedResponse<LogEntry>>("/logs?limit=100"),
    refetchInterval: 15_000,
  });
}

export function useApproveAction() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: { id: string; action: "approve" | "deny" }) =>
      poster(`/approvals/${body.id}/${body.action}`, {}),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["approvals"] });
    },
  });
}

export function useStartWorkflow() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (body: { templateId: string; params?: Record<string, string> }) =>
      poster("/workflows/start", body),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["workflows"] });
    },
  });
}
