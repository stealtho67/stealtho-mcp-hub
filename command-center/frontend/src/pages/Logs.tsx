import { useState, useRef, useEffect } from "react";
import { Search, RefreshCw, Copy, ArrowDown, Filter, X } from "lucide-react";
import StatusBadge from "@/components/StatusBadge";
import { useLogs } from "@/hooks/useApi";
import { mockLogs } from "@/lib/mockData";
import { formatDate } from "@/lib/utils";

export default function Logs() {
  const [search, setSearch] = useState("");
  const [severityFilter, setSeverityFilter] = useState<string>("all");
  const [autoRefresh, setAutoRefresh] = useState(true);
  const { data: apiData } = useLogs();
  const [logs, setLogs] = useState(mockLogs);
  const scrollRef = useRef<HTMLDivElement>(null);
  const [atBottom, setAtBottom] = useState(true);

  const severities = ["all", "info", "warn", "error"];

  const effectiveLogs = apiData?.entries ?? logs;

  useEffect(() => {
    if (apiData?.entries) {
      setLogs(apiData.entries as any);
    }
  }, [apiData]);

  const filtered = effectiveLogs.filter((log: any) => {
    if (severityFilter !== "all" && log.severity !== severityFilter) return false;
    if (search) {
      const q = search.toLowerCase();
      if (
        !log.message.toLowerCase().includes(q) &&
        !log.source.toLowerCase().includes(q) &&
        !(log.agent || "").toLowerCase().includes(q)
      )
        return false;
    }
    return true;
  });

  const handleScroll = () => {
    if (!scrollRef.current) return;
    const { scrollTop, scrollHeight, clientHeight } = scrollRef.current;
    setAtBottom(scrollHeight - scrollTop - clientHeight < 50);
  };

  const scrollToBottom = () => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  };

  useEffect(() => {
    if (autoRefresh && atBottom) {
      scrollToBottom();
    }
  }, [logs, autoRefresh, atBottom]);

  const copyLogs = () => {
    const text = filtered
      .map((l) => `[${formatDate(l.timestamp)}] [${l.source}] [${l.severity.toUpperCase()}] ${l.message}`)
      .join("\n");
    navigator.clipboard.writeText(text);
  };

  return (
    <div className="flex h-full flex-col space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold tracking-tight">Logs</h1>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setAutoRefresh(!autoRefresh)}
            className={`inline-flex items-center gap-1 rounded px-3 py-1.5 text-xs font-medium transition ${
              autoRefresh
                ? "bg-stealtho-green/20 text-stealtho-green"
                : "bg-stealtho-surface text-gray-400"
            }`}
          >
            <RefreshCw className={`h-3 w-3 ${autoRefresh ? "animate-spin" : ""}`} />
            Auto-refresh
          </button>
          <button
            onClick={copyLogs}
            className="inline-flex items-center gap-1 rounded border border-stealtho-border px-3 py-1.5 text-xs font-medium text-gray-300 hover:bg-stealtho-blue/20"
          >
            <Copy className="h-3 w-3" />
            Copy
          </button>
          <button
            onClick={() => setLogs(mockLogs)}
            className="inline-flex items-center gap-1 rounded border border-stealtho-cyan/30 px-3 py-1.5 text-xs font-medium text-stealtho-cyan hover:bg-stealtho-cyan/10"
          >
            <ArrowDown className="h-3 w-3" />
            View Latest
          </button>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-3">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-500" />
          <input
            type="text"
            placeholder="Search logs..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-md border border-stealtho-border bg-stealtho-surface py-2 pl-10 pr-3 text-sm text-gray-200 placeholder-gray-500 outline-none focus:border-stealtho-cyan/50 focus:ring-1 focus:ring-stealtho-cyan/30"
          />
          {search && (
            <button
              onClick={() => setSearch("")}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-300"
            >
              <X className="h-3 w-3" />
            </button>
          )}
        </div>
        <div className="flex items-center gap-1">
          <Filter className="h-3.5 w-3.5 text-stealtho-gray-light" />
          {severities.map((s) => (
            <button
              key={s}
              onClick={() => setSeverityFilter(s)}
              className={`rounded px-2.5 py-1 text-xs font-medium transition ${
                severityFilter === s
                  ? "bg-stealtho-cyan/20 text-stealtho-cyan ring-1 ring-stealtho-cyan/30"
                  : "bg-stealtho-surface text-gray-400 hover:bg-stealtho-blue/20"
              }`}
            >
              {s === "all" ? "All" : s.charAt(0).toUpperCase() + s.slice(1)}
            </button>
          ))}
        </div>
      </div>

      <div
        ref={scrollRef}
        onScroll={handleScroll}
        className="flex-1 overflow-y-auto rounded-lg border border-stealtho-border bg-stealtho-surface"
      >
        <div className="min-w-[600px]">
          {filtered.map((log) => (
            <div
              key={log.id}
              className="flex items-start gap-3 border-b border-stealtho-border/50 px-4 py-2 text-sm hover:bg-stealtho-blue/10"
            >
              <span className="w-28 flex-shrink-0 text-xs text-stealtho-gray-light font-mono">
                {formatDate(log.timestamp)}
              </span>
              <span className="w-20 flex-shrink-0 text-xs font-medium text-stealtho-cyan font-mono">
                [{log.source}]
              </span>
              {log.agent && (
                <span className="w-16 flex-shrink-0 text-xs text-stealtho-blue-light font-mono">
                  {log.agent}
                </span>
              )}
              <StatusBadge status={log.severity} size="sm" />
              <span className="flex-1 text-gray-300 font-mono text-xs">{log.message}</span>
            </div>
          ))}
          {filtered.length === 0 && (
            <div className="flex items-center justify-center py-12 text-sm text-stealtho-gray-light">
              No matching log entries
            </div>
          )}
        </div>
      </div>

      {!atBottom && (
        <button
          onClick={scrollToBottom}
          className="fixed bottom-8 right-8 z-40 rounded-full bg-stealtho-cyan/20 p-2 text-stealtho-cyan shadow-lg transition hover:bg-stealtho-cyan/30"
        >
          <ArrowDown className="h-5 w-5" />
        </button>
      )}
    </div>
  );
}
