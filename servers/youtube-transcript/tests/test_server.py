"""Tests for the youtube-transcript MCP server."""

import pytest
from src.server import (
    mcp,
    _extract_video_id,
    _format_timestamp,
)


def test_mcp_server_created() -> None:
    assert mcp is not None
    assert mcp.name == "youtube-transcript"


def test_tools_registered() -> None:
    tool_names = {tool.name for tool in mcp._tool_manager.list_tools()}
    expected = {
        "get_transcript",
        "get_video_metadata",
        "get_timed_transcript",
        "summarize_video",
        "extract_steps_from_video",
        "get_available_languages",
    }
    for name in expected:
        assert name in tool_names, f"Tool '{name}' is not registered"


def test_extract_video_id_from_full_url() -> None:
    urls = [
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://youtu.be/dQw4w9WgXcQ",
        "https://www.youtube.com/embed/dQw4w9WgXcQ",
        "https://www.youtube.com/shorts/dQw4w9WgXcQ",
    ]
    for url in urls:
        assert _extract_video_id(url) == "dQw4w9WgXcQ", f"Failed for {url}"


def test_extract_video_id_from_raw_id() -> None:
    assert _extract_video_id("dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_extract_video_id_from_url_with_params() -> None:
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=30s&ab_channel=foo"
    assert _extract_video_id(url) == "dQw4w9WgXcQ"


def test_extract_video_id_invalid() -> None:
    with pytest.raises(ValueError):
        _extract_video_id("")


def test_format_timestamp_seconds() -> None:
    assert _format_timestamp(65.3, "seconds") == "65.3s"
    assert _format_timestamp(0.0, "seconds") == "0.0s"


def test_format_timestamp_timestamp() -> None:
    assert _format_timestamp(65.3) == "1:05"
    assert _format_timestamp(3661.0) == "1:01:01"
    assert _format_timestamp(0.0) == "0:00"


def test_get_transcript_invalid_video() -> None:
    """Should raise for a video ID that clearly does not exist."""
    from src.server import get_transcript

    with pytest.raises(Exception):
        get_transcript("XXXXXXXXXXX")


def test_get_video_metadata_invalid_video() -> None:
    """Should raise for a video ID that clearly does not exist."""
    from src.server import get_video_metadata

    with pytest.raises(Exception):
        get_video_metadata("XXXXXXXXXXX")
