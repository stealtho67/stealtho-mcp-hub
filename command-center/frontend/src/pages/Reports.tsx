import { useState, useEffect } from "react";
import { Download, ExternalLink, Clock, Search } from "lucide-react";
import StatusBadge from "@/components/StatusBadge";

const BASE_URL = import.meta.env.VITE_API_URL || "/api";

interface Report {
  id: string;
  title: string;
  type: string;
  agent: string;
  project: string;
  created_at: string;
  summary: string;
}

const reportTypes = ["all", "build", "debug", "research", "release", "health", "handoff", "report"];

export default function Reports() {
  const [search, setSearch] = useState("");
  const [typeFilter, setTypeFilter] = useState("all");
  const [reports, setReports] = useState<Report[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`${BASE_URL}/reports?limit=100`)
      .then((r) => r.json())
      .then((data) => {
        if (data?.entries) setReports(data.entries);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const filtered = reports.filter((r) => {
    if (typeFilter !== "all" && r.type !== typeFilter) return false;
    if (search && !r.title.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">Reports</h1>
        <span className="text-xs text-stealtho-gray-light">{loading ? "Loading..." : `${filtered.length} reports`}</span>
      </div>

      <div className="flex flex-wrap items-center gap-4">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            placeholder="Search reports..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-md border border-stealtho-border bg-stealtho-surface py-2 pl-10 pr-3 text-sm text-gray-200 placeholder-gray-500 outline-none focus:border-stealtho-cyan/50 focus:ring-1 focus:ring-stealtho-cyan/30"
          />
        </div>
        <div className="flex gap-1">
          {reportTypes.map((t) => (
            <button
              key={t}
              onClick={() => setTypeFilter(t)}
              className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                typeFilter === t
                  ? "bg-stealtho-cyan/20 text-stealtho-cyan ring-1 ring-stealtho-cyan/30"
                  : "bg-stealtho-surface text-gray-400 hover:bg-stealtho-blue/20"
              }`}
            >
              {t.charAt(0).toUpperCase() + t.slice(1)}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-12 text-sm text-stealtho-gray-light">Loading reports...</div>
      ) : (
        <div className="space-y-2">
          {filtered.map((report) => (
            <div
              key={report.id}
              className="rounded-lg border border-stealtho-border bg-stealtho-surface p-4 transition hover:border-stealtho-cyan/30"
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <StatusBadge status={report.type} size="sm" />
                    <h3 className="font-medium text-white">{report.title}</h3>
                  </div>
                  <p className="text-sm text-stealtho-gray-light mb-2">{report.summary}</p>
                  <div className="flex items-center gap-4 text-xs text-stealtho-gray-light">
                    <span>{report.agent || "system"}</span>
                    {report.project && <span>{report.project}</span>}
                    {report.created_at && (
                      <span className="flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        {new Date(report.created_at).toLocaleDateString("en-US", { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" })}
                      </span>
                    )}
                  </div>
                </div>
                <div className="flex gap-2 ml-4">
                  <button className="rounded-md border border-stealtho-border p-2 text-stealtho-gray-light hover:bg-stealtho-blue/20 hover:text-gray-200">
                    <ExternalLink className="h-4 w-4" />
                  </button>
                  <button className="rounded-md border border-stealtho-border p-2 text-stealtho-gray-light hover:bg-stealtho-blue/20 hover:text-gray-200">
                    <Download className="h-4 w-4" />
                  </button>
                </div>
              </div>
            </div>
          ))}
          {filtered.length === 0 && (
            <div className="flex items-center justify-center py-12 text-sm text-stealtho-gray-light">No reports found</div>
          )}
        </div>
      )}
    </div>
  );
}
