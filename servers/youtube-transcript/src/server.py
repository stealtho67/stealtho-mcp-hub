import re
import time
import textwrap
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter

mcp = FastMCP("youtube-transcript")

# Rate limiter: max 10 requests per minute
_request_timestamps: list[float] = []


def _check_rate_limit() -> None:
    now = time.time()
    cutoff = now - 60.0
    while _request_timestamps and _request_timestamps[0] < cutoff:
        _request_timestamps.pop(0)
    if len(_request_timestamps) >= 10:
        raise RuntimeError("Rate limit exceeded: max 10 requests per minute")
    _request_timestamps.append(now)


def _extract_video_id(video_input: str) -> str:
    patterns = [
        r"(?:v=|/v/|youtu\.be/|/embed/|/shorts/)([A-Za-z0-9_-]{11})",
        r"^([A-Za-z0-9_-]{11})$",
    ]
    for pattern in patterns:
        match = re.search(pattern, video_input)
        if match:
            return match.group(1)
    raise ValueError(f"Could not extract video ID from: {video_input}")


def _get_transcript_data(video_id: str, languages: list[str] | None = None) -> list[dict[str, Any]]:
    _check_rate_limit()
    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
    except Exception as e:
        raise RuntimeError(f"Failed to list transcripts for video {video_id}: {e}")

    if languages:
        for lang in languages:
            try:
                transcript = transcript_list.find_transcript([lang])
                return transcript.fetch()
            except Exception:
                continue

    try:
        transcript = transcript_list.find_manually_created_transcript(
            transcript_list._translation_languages or ["en"]
        )
        return transcript.fetch()
    except Exception:
        pass

    try:
        transcript = transcript_list.find_generated_transcript(
            transcript_list._translation_languages or ["en"]
        )
        return transcript.fetch()
    except Exception as e:
        raise RuntimeError(f"No transcript available for video {video_id}: {e}")


def _fetch_oembed(video_id: str) -> dict[str, Any]:
    _check_rate_limit()
    url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
    with httpx.Client(timeout=10) as client:
        resp = client.get(url)
        resp.raise_for_status()
        return resp.json()


def _format_timestamp(seconds: float, fmt: str = "timestamp") -> str:
    if fmt == "seconds":
        return f"{seconds:.1f}s"
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


@mcp.tool()
def get_transcript(
    video_id: str,
    languages: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Get transcript for a YouTube video.

    Args:
        video_id: YouTube video ID or full URL.
        languages: Optional list of language codes to try (e.g., ["en", "es"]).
    """
    vid = _extract_video_id(video_id)
    data = _get_transcript_data(vid, languages)
    return [{"text": entry["text"], "start": entry["start"], "duration": entry["duration"]} for entry in data]


@mcp.tool()
def get_video_metadata(video_id: str) -> dict[str, Any]:
    """Get metadata for a YouTube video (title, channel, description, length, view count).

    Args:
        video_id: YouTube video ID or full URL.
    """
    vid = _extract_video_id(video_id)
    oembed = _fetch_oembed(vid)

    metadata: dict[str, Any] = {
        "title": oembed.get("title", ""),
        "author_name": oembed.get("author_name", ""),
        "author_url": oembed.get("author_url", ""),
        "type": oembed.get("type", ""),
        "thumbnail_url": oembed.get("thumbnail_url", ""),
        "provider_url": oembed.get("provider_url", ""),
    }

    # Try to get transcript data for duration / additional info
    try:
        transcript_data = _get_transcript_data(vid)
        if transcript_data:
            last_entry = transcript_data[-1]
            metadata["duration_seconds"] = round(last_entry["start"] + last_entry["duration"], 1)
    except Exception:
        pass

    return metadata


@mcp.tool()
def get_timed_transcript(
    video_id: str,
    time_format: str = "timestamp",
) -> str:
    """Get transcript with timestamps formatted for readability.

    Args:
        video_id: YouTube video ID or full URL.
        time_format: 'seconds' or 'timestamp' (default: 'timestamp').
    """
    vid = _extract_video_id(video_id)
    data = _get_transcript_data(vid)

    lines: list[str] = []
    for entry in data:
        ts = _format_timestamp(entry["start"], time_format)
        lines.append(f"[{ts}] {entry['text']}")

    return "\n".join(lines)


@mcp.tool()
def summarize_video(
    video_id: str,
    max_length: int = 500,
) -> str:
    """Get a condensed summary of a YouTube video transcript.

    Args:
        video_id: YouTube video ID or full URL.
        max_length: Maximum character length of the summary (default: 500).
    """
    vid = _extract_video_id(video_id)
    data = _get_transcript_data(vid)
    full_text = " ".join(entry["text"] for entry in data)

    if len(full_text) <= max_length:
        return full_text

    sentences = re.split(r"(?<=[.!?])\s+", full_text)
    chunks: list[str] = []
    current = ""

    for sentence in sentences:
        if len(current) + len(sentence) + 1 <= max_length:
            current = (current + " " + sentence).strip()
        else:
            if current:
                chunks.append(current)
            current = sentence
            if len(chunks) >= 3:
                break

    if current:
        chunks.append(current)

    if not chunks:
        return full_text[:max_length]

    result = " ... ".join(chunks)
    if len(result) > max_length:
        result = result[:max_length].rsplit(" ", 1)[0] + "..."

    return result


@mcp.tool()
def extract_steps_from_video(video_id: str) -> list[dict[str, Any]]:
    """Extract step-by-step instructions from tutorial videos.

    Args:
        video_id: YouTube video ID or full URL.
    """
    vid = _extract_video_id(video_id)
    data = _get_transcript_data(vid)

    steps: list[dict[str, Any]] = []
    step_texts: list[str] = []
    step_start = data[0]["start"]
    min_gap = 3.0
    min_step_words = 5

    for i, entry in enumerate(data):
        step_texts.append(entry["text"])
        next_start = data[i + 1]["start"] if i + 1 < len(data) else None

        if next_start is not None and (next_start - (entry["start"] + entry["duration"])) >= min_gap:
            combined = " ".join(step_texts).strip()
            if len(combined.split()) >= min_step_words:
                steps.append({
                    "step": len(steps) + 1,
                    "start_time": round(step_start, 1),
                    "description": combined,
                })
            step_texts = []
            step_start = next_start

    if step_texts:
        combined = " ".join(step_texts).strip()
        if len(combined.split()) >= min_step_words:
            steps.append({
                "step": len(steps) + 1,
                "start_time": round(step_start, 1),
                "description": combined,
            })

    return steps


@mcp.tool()
def get_available_languages(video_id: str) -> list[dict[str, str]]:
    """List available transcript languages for a YouTube video.

    Args:
        video_id: YouTube video ID or full URL.
    """
    vid = _extract_video_id(video_id)
    _check_rate_limit()
    transcript_list = YouTubeTranscriptApi.list_transcripts(vid)
    languages: list[dict[str, str]] = []
    for t in transcript_list:
        languages.append({
            "language": t.language,
            "language_code": t.language_code,
            "is_generated": str(t.is_generated),
        })
    return languages


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
