import { useState, useEffect } from "react";
import { Save, RefreshCw, Terminal, Shield, Palette, Globe, HardDrive, CheckCircle2 } from "lucide-react";

const BASE_URL = import.meta.env.VITE_API_URL || "/api";

const defaultSettings: Record<string, string> = {
  command_center_name: "StealthO Agent Command Center",
  refresh_rate: "30",
  auto_refresh: "true",
  show_notifications: "true",
  theme: "dark",
  compact_mode: "false",
  approval_mode: "strict",
  auto_approve_low_risk: "true",
  max_retries: "3",
  max_runtime_minutes: "60",
  gateway_mode: "local",
  mcp_host: "localhost",
  mcp_port: "8080",
  expose_dashboard: "false",
  workspace_path: "C:\\AI-Agent-Workspace",
  db_path: "command-center/data/command-center.db",
  logs_path: "StealthO-MCP-Hub/logs",
};

const settingMeta: Record<string, { group: string; label: string; type: string; options?: string[] }> = {
  command_center_name: { group: "general", label: "Command Center Name", type: "text" },
  refresh_rate: { group: "general", label: "Dashboard Refresh Rate (s)", type: "number" },
  auto_refresh: { group: "general", label: "Auto-refresh Dashboard", type: "toggle" },
  show_notifications: { group: "general", label: "Show Notifications", type: "toggle" },
  theme: { group: "appearance", label: "Theme", type: "select", options: ["dark", "light", "system"] },
  compact_mode: { group: "appearance", label: "Compact Mode", type: "toggle" },
  approval_mode: { group: "safety", label: "Approval Mode", type: "select", options: ["strict", "relaxed", "disabled"] },
  auto_approve_low_risk: { group: "safety", label: "Auto-approve Low Risk", type: "toggle" },
  max_retries: { group: "safety", label: "Max Retries per Task", type: "number" },
  max_runtime_minutes: { group: "safety", label: "Max Runtime (minutes)", type: "number" },
  gateway_mode: { group: "network", label: "Gateway Mode", type: "select", options: ["local", "sse", "network"] },
  mcp_host: { group: "network", label: "MCP Gateway Host", type: "text" },
  mcp_port: { group: "network", label: "MCP Gateway Port", type: "number" },
  expose_dashboard: { group: "network", label: "Expose Dashboard on Network", type: "toggle" },
  workspace_path: { group: "storage", label: "Workspace Root", type: "text" },
  db_path: { group: "storage", label: "Database Path", type: "text" },
  logs_path: { group: "storage", label: "Logs Directory", type: "text" },
};

const groups = [
  { id: "general", name: "General", icon: Terminal, keys: ["command_center_name", "refresh_rate", "auto_refresh", "show_notifications"] },
  { id: "appearance", name: "Appearance", icon: Palette, keys: ["theme", "compact_mode"] },
  { id: "safety", name: "Safety & Approvals", icon: Shield, keys: ["approval_mode", "auto_approve_low_risk", "max_retries", "max_runtime_minutes"] },
  { id: "network", name: "Network & MCP", icon: Globe, keys: ["gateway_mode", "mcp_host", "mcp_port", "expose_dashboard"] },
  { id: "storage", name: "Storage & Paths", icon: HardDrive, keys: ["workspace_path", "db_path", "logs_path"] },
];

export default function Settings() {
  const [values, setValues] = useState<Record<string, string>>({ ...defaultSettings });
  const [saved, setSaved] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${BASE_URL}/settings`)
      .then((r) => r.json())
      .then((data) => {
        if (data && typeof data === "object") {
          setValues((prev) => ({ ...prev, ...data }));
        }
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const updateValue = (key: string, val: string) => {
    setValues((prev) => ({ ...prev, [key]: val }));
  };

  const handleSave = async () => {
    try {
      await fetch(`${BASE_URL}/settings/batch`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(values),
      });
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    } catch {}
  };

  const toggleVal = (key: string) => {
    updateValue(key, values[key] === "true" ? "false" : "true");
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-16 text-sm text-stealtho-gray-light">
        Loading settings...
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">Settings</h1>
        <button
          onClick={handleSave}
          className="inline-flex items-center gap-2 rounded-md bg-stealtho-cyan/20 px-4 py-2 text-sm font-medium text-stealtho-cyan transition hover:bg-stealtho-cyan/30"
        >
          {saved ? <CheckCircle2 className="h-4 w-4" /> : <Save className="h-4 w-4" />}
          {saved ? "Saved!" : "Save Settings"}
        </button>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {groups.map((group) => (
          <div key={group.id} className="rounded-lg border border-stealtho-border bg-stealtho-surface p-4">
            <div className="mb-4 flex items-center gap-2">
              <group.icon className="h-4 w-4 text-stealtho-cyan" />
              <h2 className="text-sm font-semibold uppercase tracking-wider text-stealtho-gray-light">{group.name}</h2>
            </div>
            <div className="space-y-3">
              {group.keys.map((key) => {
                const meta = settingMeta[key];
                if (!meta) return null;
                const currentVal = values[key] ?? "";
                return (
                  <div key={key} className="flex items-center justify-between">
                    <label className="text-sm text-gray-300">{meta.label}</label>
                    {meta.type === "toggle" ? (
                      <button
                        onClick={() => toggleVal(key)}
                        className={`relative h-5 w-9 rounded-full transition ${currentVal === "true" ? "bg-stealtho-cyan" : "bg-stealtho-blue"}`}
                      >
                        <span className={`absolute top-0.5 h-4 w-4 rounded-full bg-white transition ${currentVal === "true" ? "right-0.5" : "left-0.5"}`} />
                      </button>
                    ) : meta.type === "select" ? (
                      <select
                        value={currentVal}
                        onChange={(e) => updateValue(key, e.target.value)}
                        className="rounded-md border border-stealtho-border bg-stealtho-darker px-2 py-1 text-xs text-gray-200 outline-none focus:border-stealtho-cyan/50"
                      >
                        {(meta.options || []).map((opt) => (
                          <option key={opt} value={opt}>{opt}</option>
                        ))}
                      </select>
                    ) : (
                      <input
                        type={meta.type}
                        value={currentVal}
                        onChange={(e) => updateValue(key, e.target.value)}
                        className="w-48 rounded-md border border-stealtho-border bg-stealtho-darker px-2 py-1 text-xs text-gray-200 outline-none focus:border-stealtho-cyan/50"
                      />
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </div>

      <div className="rounded-lg border border-stealtho-border bg-stealtho-surface p-4">
        <h2 className="mb-3 text-sm font-semibold uppercase tracking-wider text-stealtho-gray-light">System Actions</h2>
        <div className="flex flex-wrap gap-3">
          <button
            onClick={async () => {
              const res = await fetch(`${BASE_URL}/settings/batch`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(defaultSettings),
              });
              if (res.ok) { setValues({ ...defaultSettings }); setSaved(true); setTimeout(() => setSaved(false), 2000); }
            }}
            className="inline-flex items-center gap-2 rounded-md border border-stealtho-cyan/30 px-4 py-2 text-sm font-medium text-stealtho-cyan transition hover:bg-stealtho-cyan/10"
          >
            <RefreshCw className="h-4 w-4" />
            Reset to Defaults
          </button>
          <button
            onClick={async () => {
              const res = await fetch(`${BASE_URL}/health`);
              const data = await res.json();
              alert(JSON.stringify(data.checks || data, null, 2));
            }}
            className="inline-flex items-center gap-2 rounded-md border border-stealtho-border px-4 py-2 text-sm font-medium text-gray-300 transition hover:bg-stealtho-blue/20"
          >
            <Terminal className="h-4 w-4" />
            Run Diagnostics
          </button>
        </div>
      </div>
    </div>
  );
}
