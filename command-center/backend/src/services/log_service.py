import os
import re
from datetime import datetime
from pathlib import Path
from typing import List, Optional

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
LOGS_DIR = WORKSPACE_ROOT / "logs"


def _parse_log_entry(line: str, source: str) -> Optional[dict]:
    patterns = [
        r"\[(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?)\]\s+\[(\w+)\]\s+(.+)",
        r"(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?)\s+(\w+)\s+(.+)",
        r"(\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})\s+(\w+)\s+(.+)",
    ]
    for pattern in patterns:
        match = re.match(pattern, line)
        if match:
            groups = match.groups()
            ts_str = groups[0]
            try:
                if "T" in ts_str:
                    timestamp = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                else:
                    timestamp = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
            except (ValueError, IndexError):
                timestamp = datetime.utcnow()
            severity = groups[1].upper() if len(groups) > 1 else "INFO"
            message = groups[-1]
            return {
                "timestamp": timestamp.isoformat(),
                "severity": severity if severity in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL") else "INFO",
                "message": message,
                "source": source,
            }
    return None


def _infer_severity_from_file(source: str) -> Optional[str]:
    base = os.path.basename(source).lower()
    if "error" in base:
        return "ERROR"
    if "warn" in base:
        return "WARNING"
    if "debug" in base:
        return "DEBUG"
    return None


def get_logs(
    source: Optional[str] = None,
    severity: Optional[str] = None,
    agent: Optional[str] = None,
    server: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> dict:
    if not LOGS_DIR.exists():
        return {"entries": [], "total": 0, "limit": limit, "offset": offset}

    log_files = []
    if source:
        specific = LOGS_DIR / source
        if specific.exists() and specific.is_file():
            log_files.append(specific)
        else:
            for ext in ("*.log", "*.txt", "*.out", "*.err"):
                matched = list(LOGS_DIR.glob(f"{source}{ext}"))
                log_files.extend(matched)
    else:
        for ext in ("*.log", "*.txt", "*.out", "*.err"):
            log_files.extend(sorted(LOGS_DIR.glob(ext)))

    all_entries = []
    for lf in log_files:
        try:
            text = lf.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        source_name = lf.name
        inferred_severity = _infer_severity_from_file(source_name)
        for line in text.split("\n"):
            line = line.strip()
            if not line:
                continue
            entry = _parse_log_entry(line, source_name)
            if entry:
                if not entry.get("severity") and inferred_severity:
                    entry["severity"] = inferred_severity
                all_entries.append(entry)

    all_entries.sort(key=lambda e: e.get("timestamp", ""), reverse=True)

    if severity:
        severity_upper = severity.upper()
        all_entries = [e for e in all_entries if e.get("severity") == severity_upper]
    if agent:
        all_entries = [e for e in all_entries if agent.lower() in e.get("message", "").lower()]
    if server:
        all_entries = [e for e in all_entries if server.lower() in e.get("message", "").lower()]

    total = len(all_entries)
    page = all_entries[offset:offset + limit]

    return {"entries": page, "total": total, "limit": limit, "offset": offset}
