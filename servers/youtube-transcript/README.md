# YouTube Transcript MCP Server

An MCP server that lets AI agents extract and analyze YouTube video transcripts.

## Tools

| Tool | Description |
|------|-------------|
| `get_transcript` | Get transcript for a YouTube video. Returns array of `{text, start, duration}`. Supports multiple languages. |
| `get_video_metadata` | Get video metadata (title, channel, description, thumbnail). Uses YouTube oEmbed API. |
| `get_timed_transcript` | Get transcript with formatted timestamps. Supports `seconds` or `timestamp` format. |
| `summarize_video` | Get a condensed paragraph summary of the transcript. |
| `extract_steps_from_video` | Extract step-by-step instructions from tutorial videos, segmented by timing gaps. |
| `get_available_languages` | List available transcript languages for a video. |

## Usage Examples

### Get transcript
```python
result = await call_tool("get_transcript", {
    "video_id": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
})
```

### Get transcript in specific language
```python
result = await call_tool("get_transcript", {
    "video_id": "dQw4w9WgXcQ",
    "languages": ["es", "en"]
})
```

### Get timed transcript
```python
result = await call_tool("get_timed_transcript", {
    "video_id": "dQw4w9WgXcQ",
    "time_format": "seconds"
})
```

### Get video metadata
```python
result = await call_tool("get_video_metadata", {
    "video_id": "dQw4w9WgXcQ"
})
```

### Summarize
```python
result = await call_tool("summarize_video", {
    "video_id": "dQw4w9WgXcQ",
    "max_length": 300
})
```

### Extract steps
```python
result = await call_tool("extract_steps_from_video", {
    "video_id": "dQw4w9WgXcQ"
})
```

## Build

```bash
docker build -t mcp/youtube-transcript .
```

## Test

```bash
pip install -r requirements.txt pytest
pytest tests/
```

## Run (stdio)

```bash
python -m src.server
```

## Configuration

Add to your MCP client config:

```json
{
  "mcpServers": {
    "youtube-transcript": {
      "command": "docker",
      "args": ["run", "--rm", "-i", "mcp/youtube-transcript"]
    }
  }
}
```

Or for local execution:

```json
{
  "mcpServers": {
    "youtube-transcript": {
      "command": "python",
      "args": ["-m", "src.server"],
      "cwd": "/path/to/youtube-transcript"
    }
  }
}
```

## Rate Limits

The server enforces a maximum of 10 requests per minute. Exceeding this returns an error.
