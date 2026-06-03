# game-clipper-tools MCP Server

Inspection and reporting tools for the StealthO AI Game Clipper project, designed to work with Codex and any MCP-compatible host.

## Purpose

This MCP server exposes tools that help inspect video files, list exports, read render logs, run ffprobe, execute release checks, and save pipeline reports — all over stdio.

## Tools

| Tool | Description |
|---|---|
| `inspect_video_file` | Returns filename, size, existence, and extension for a given video file. Does not call ffprobe. |
| `list_game_clipper_exports` | Lists export files in the exports directory with sizes and modification dates. |
| `read_render_logs` | Returns the last N lines of a render log file. |
| `run_ffmpeg_probe` | Runs `ffprobe -v quiet -print_format json -show_format -show_streams` and returns JSON output. |
| `run_release_check` | Verifies key project files exist, source directory is present, and version is set. Returns a PASS/FAIL report. |
| `save_clip_pipeline_report` | Saves a timestamped pipeline report JSON to `workspace/reports/`. |

## Required Mounts

When running in Docker, mount your workspace:

```
-v /path/to/workspace/projects/game-clipper:/workspace/game-clipper
```

The reports directory (`/workspace/reports`) is created automatically on first save.

## ffprobe Dependency

The `run_ffmpeg_probe` tool requires `ffprobe` (from FFmpeg) to be installed and on the system PATH. Without it, the tool returns an error.

Install via:

```bash
apt-get update && apt-get install -y ffmpeg
```

Or use the `jrottenberg/ffmpeg` base image.

## Build

```bash
docker build -t game-clipper-tools .
```

## Test

```bash
pip install -r requirements.txt
pip install pytest pytest-anyio
python -m pytest tests/
```

## Run

```bash
docker run --rm -i \
  -v /path/to/workspace/projects/game-clipper:/workspace/game-clipper \
  game-clipper-tools
```

Or directly with Python:

```bash
python src/server.py
```
