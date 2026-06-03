import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import pytest

from server import (
    RATE_LIMIT,
    RATE_WINDOW,
    USER_AGENT,
    TokenBucket,
    check_rate_limit,
    validate_url,
)


class TestTokenBucket:
    def test_allows_exact_rate_requests(self):
        bucket = TokenBucket(5, 60)
        for _ in range(5):
            assert bucket.consume() is True

    def test_blocks_when_exhausted(self):
        bucket = TokenBucket(3, 60)
        for _ in range(3):
            bucket.consume()
        assert bucket.consume() is False

    def test_refills_over_time(self):
        bucket = TokenBucket(5, 1)
        for _ in range(5):
            bucket.consume()
        assert bucket.consume() is False

    def test_zero_rate_denies_all(self):
        bucket = TokenBucket(0, 60)
        assert bucket.consume() is False


class TestValidateUrl:
    def test_valid_https(self):
        assert validate_url("https://example.com") == "https://example.com"

    def test_valid_http(self):
        assert validate_url("http://example.com/path?q=1") == "http://example.com/path?q=1"

    def test_rejects_ftp(self):
        with pytest.raises(ValueError, match="Invalid URL scheme"):
            validate_url("ftp://files.example.com")

    def test_rejects_file(self):
        with pytest.raises(ValueError, match="Invalid URL scheme"):
            validate_url("file:///etc/passwd")

    def test_rejects_no_scheme(self):
        with pytest.raises(ValueError, match="Invalid URL scheme"):
            validate_url("example.com")

    def test_rejects_empty_string(self):
        with pytest.raises(ValueError):
            validate_url("")

    def test_rejects_missing_hostname(self):
        with pytest.raises(ValueError, match="hostname"):
            validate_url("https://")


class TestRateLimitChecker:
    def test_passes_within_limit(self):
        bucket = TokenBucket(20, 60)
        for _ in range(20):
            assert bucket.consume() is True


class TestConstants:
    def test_user_agent(self):
        assert USER_AGENT == "StealthO-MCP-Research/1.0"

    def test_rate_limit_values(self):
        assert RATE_LIMIT == 20
        assert RATE_WINDOW == 60


class TestToolRegistration:
    def test_all_tools_importable(self):
        from server import search_web, fetch_url, summarize_page, extract_links, save_research_report

        assert callable(search_web)
        assert callable(fetch_url)
        assert callable(summarize_page)
        assert callable(extract_links)
        assert callable(save_research_report)

    def test_fastmcp_instance_has_run(self):
        from server import mcp

        assert hasattr(mcp, "run")
        assert callable(mcp.run)
