import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(date: string | Date): string {
  const d = new Date(date);
  return d.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function formatDuration(seconds: number): string {
  if (seconds < 60) return `${seconds}s`;
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ${seconds % 60}s`;
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  return `${h}h ${m}m`;
}

export function statusColor(status: string): string {
  const map: Record<string, string> = {
    healthy: "text-stealtho-green",
    online: "text-stealtho-green",
    green: "text-stealtho-green",
    working: "text-stealtho-cyan",
    busy: "text-stealtho-cyan",
    blue: "text-stealtho-cyan",
    pending: "text-stealtho-amber",
    waiting: "text-stealtho-amber",
    yellow: "text-stealtho-amber",
    error: "text-stealtho-red",
    failed: "text-stealtho-red",
    critical: "text-stealtho-red",
    red: "text-stealtho-red",
    offline: "text-stealtho-gray",
    idle: "text-stealtho-gray-light",
    gray: "text-stealtho-gray-light",
    active: "text-stealtho-green",
    in_progress: "text-stealtho-cyan",
    backlog: "text-stealtho-gray-light",
    ready: "text-stealtho-blue-light",
    blocked: "text-stealtho-red",
    done: "text-stealtho-green",
    info: "text-stealtho-cyan",
    warn: "text-stealtho-amber",
  };
  return map[status] || "text-gray-400";
}

export function statusBgColor(status: string): string {
  const map: Record<string, string> = {
    healthy: "bg-stealtho-green",
    online: "bg-stealtho-green",
    green: "bg-stealtho-green",
    working: "bg-stealtho-cyan",
    busy: "bg-stealtho-cyan",
    blue: "bg-stealtho-cyan",
    pending: "bg-stealtho-amber",
    waiting: "bg-stealtho-amber",
    yellow: "bg-stealtho-amber",
    error: "bg-stealtho-red",
    failed: "bg-stealtho-red",
    critical: "bg-stealtho-red",
    red: "bg-stealtho-red",
    offline: "bg-stealtho-gray",
    idle: "bg-stealtho-gray-light",
    gray: "bg-stealtho-gray-light",
    active: "bg-stealtho-green",
    in_progress: "bg-stealtho-cyan",
    backlog: "bg-stealtho-gray-light",
    ready: "bg-stealtho-blue-light",
    blocked: "bg-stealtho-red",
    done: "bg-stealtho-green",
    info: "bg-stealtho-cyan",
    warn: "bg-stealtho-amber",
  };
  return map[status] || "bg-gray-400";
}
