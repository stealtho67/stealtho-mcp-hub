import os
from unittest.mock import patch

import httpx
import pytest


def _mock_response(status_code: int, json_data: dict | list | None = None):
    request = httpx.Request("GET", "https://api.github.com/test")
    resp = httpx.Response(status_code=status_code, json=json_data, request=request)
    return resp


@pytest.fixture(autouse=True)
def _set_env():
    os.environ["GITHUB_TOKEN"] = "test-token"
    os.environ["APPROVAL_REQUIRED"] = "false"


def test_import_server():
    from src.server import mcp, _get_token, _get_headers, _handle_response
    assert mcp is not None
    assert callable(_get_token)
    assert callable(_get_headers)
    assert callable(_handle_response)


def test_tools_registered():
    import asyncio
    from src.server import mcp
    tools = asyncio.run(mcp.list_tools())
    tool_names = {t.name for t in tools}
    expected = {
        "list_repos", "read_repo_file", "search_repo",
        "create_branch", "create_issue", "create_pull_request",
        "read_issues", "read_pull_requests", "commit_changes",
    }
    assert tool_names == expected, f"Missing tools: {expected - tool_names}"


def test_get_token_raises_when_unset():
    from src.server import _get_token
    saved = os.environ.pop("GITHUB_TOKEN", None)
    try:
        with pytest.raises(RuntimeError, match="GITHUB_TOKEN"):
            _get_token()
    finally:
        if saved is not None:
            os.environ["GITHUB_TOKEN"] = saved


def test_get_token_returns_value():
    from src.server import _get_token
    assert _get_token() == "test-token"


def test_get_headers_includes_auth():
    from src.server import _get_headers
    headers = _get_headers()
    assert headers["Authorization"] == "Bearer test-token"
    assert headers["Accept"] == "application/vnd.github+json"


def test_handle_response_401():
    from src.server import _handle_response
    resp = _mock_response(401)
    with pytest.raises(PermissionError, match="authentication failed"):
        _handle_response(resp)


def test_handle_response_403():
    from src.server import _handle_response
    resp = _mock_response(403)
    with pytest.raises(PermissionError, match="forbidden"):
        _handle_response(resp)


def test_handle_response_404():
    from src.server import _handle_response
    resp = httpx.Response(status_code=404, request=httpx.Request("GET", "https://api.github.com/foo"))
    with pytest.raises(FileNotFoundError, match="not found"):
        _handle_response(resp)


def test_handle_response_200():
    from src.server import _handle_response
    resp = _mock_response(200, {"key": "value"})
    assert _handle_response(resp) == {"key": "value"}


def test_handle_response_raises_on_5xx():
    from src.server import _handle_response
    resp = httpx.Response(status_code=500, request=httpx.Request("GET", "https://api.github.com/foo"))
    with pytest.raises(httpx.HTTPStatusError):
        _handle_response(resp)


@patch("src.server.httpx.Client")
def test_list_repos(mock_client):
    from src.server import list_repos
    mock_instance = mock_client.return_value.__enter__.return_value
    mock_instance.get.return_value = _mock_response(200, [
        {
            "name": "repo1",
            "description": "A test repo",
            "html_url": "https://github.com/owner/repo1",
            "language": "Python",
            "stargazers_count": 10,
            "forks_count": 2,
            "private": False,
        }
    ])
    result = list_repos("testowner")
    assert len(result) == 1
    assert result[0]["name"] == "repo1"
    assert result[0]["stars"] == 10
    assert result[0]["forks"] == 2
    assert result[0]["private"] is False


@patch("src.server.httpx.Client")
def test_read_repo_file(mock_client):
    import base64
    from src.server import read_repo_file
    content_b64 = base64.b64encode(b"print('hello')").decode()
    mock_instance = mock_client.return_value.__enter__.return_value
    mock_instance.get.return_value = _mock_response(200, {
        "name": "main.py",
        "path": "src/main.py",
        "sha": "abc123",
        "size": 14,
        "encoding": "base64",
        "content": content_b64,
        "html_url": "https://github.com/owner/repo/blob/main/src/main.py",
    })
    result = read_repo_file("owner", "repo", "src/main.py")
    assert result["name"] == "main.py"
    assert "print('hello')" in result["content"]
    assert result["sha"] == "abc123"


@patch("src.server.httpx.Client")
def test_search_repo(mock_client):
    from src.server import search_repo
    mock_instance = mock_client.return_value.__enter__.return_value
    mock_instance.get.return_value = _mock_response(200, {
        "items": [
            {
                "path": "src/utils.py",
                "html_url": "https://github.com/owner/repo/blob/main/src/utils.py",
                "repository": {"full_name": "owner/repo"},
            }
        ]
    })
    result = search_repo("owner", "repo", "def hello")
    assert len(result) == 1
    assert result[0]["file_path"] == "src/utils.py"


@patch("src.server.httpx.Client")
def test_create_branch(mock_client):
    from src.server import create_branch
    mock_instance = mock_client.return_value.__enter__.return_value
    mock_instance.get.return_value = _mock_response(200, {
        "object": {"sha": "base-sha-123"}
    })
    mock_instance.post.return_value = _mock_response(201, {
        "ref": "refs/heads/new-feature",
        "object": {"sha": "new-sha-456"},
        "url": "https://api.github.com/repos/owner/repo/git/refs/heads/new-feature",
    })
    result = create_branch("owner", "repo", "new-feature")
    assert result["ref"] == "refs/heads/new-feature"
    assert result["sha"] == "new-sha-456"


@patch("src.server.httpx.Client")
def test_create_issue(mock_client):
    from src.server import create_issue
    mock_instance = mock_client.return_value.__enter__.return_value
    mock_instance.post.return_value = _mock_response(201, {
        "number": 42,
        "html_url": "https://github.com/owner/repo/issues/42",
    })
    result = create_issue("owner", "repo", "Bug", "Fix it", ["bug"])
    assert result["issue_number"] == 42
    assert "issues/42" in result["issue_url"]


@patch("src.server.httpx.Client")
def test_create_pull_request(mock_client):
    from src.server import create_pull_request
    mock_instance = mock_client.return_value.__enter__.return_value
    mock_instance.post.return_value = _mock_response(201, {
        "number": 7,
        "html_url": "https://github.com/owner/repo/pull/7",
    })
    result = create_pull_request("owner", "repo", "Feature", "body", "feature-branch", "main")
    assert result["pr_number"] == 7
    assert "pull/7" in result["pr_url"]


@patch("src.server.httpx.Client")
def test_read_issues(mock_client):
    from src.server import read_issues
    mock_instance = mock_client.return_value.__enter__.return_value
    mock_instance.get.return_value = _mock_response(200, [
        {
            "number": 1,
            "title": "Bug report",
            "state": "open",
            "body": "desc",
            "html_url": "https://github.com/owner/repo/issues/1",
            "labels": [{"name": "bug"}],
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-02T00:00:00Z",
        }
    ])
    result = read_issues("owner", "repo")
    assert len(result) == 1
    assert result[0]["title"] == "Bug report"
    assert result[0]["labels"] == ["bug"]


@patch("src.server.httpx.Client")
def test_read_pull_requests(mock_client):
    from src.server import read_pull_requests
    mock_instance = mock_client.return_value.__enter__.return_value
    mock_instance.get.return_value = _mock_response(200, [
        {
            "number": 3,
            "title": "New feature",
            "state": "open",
            "body": "desc",
            "html_url": "https://github.com/owner/repo/pull/3",
            "head": {"ref": "feature"},
            "base": {"ref": "main"},
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-02T00:00:00Z",
            "draft": False,
        }
    ])
    result = read_pull_requests("owner", "repo")
    assert len(result) == 1
    assert result[0]["head"] == "feature"
    assert result[0]["base"] == "main"


@patch("src.server.httpx.Client")
def test_commit_changes_new_file(mock_client):
    from src.server import commit_changes
    mock_instance = mock_client.return_value.__enter__.return_value
    mock_instance.get.side_effect = [
        httpx.Response(status_code=404, request=httpx.Request("GET", "https://api.github.com/owner/repo/contents/new.py")),
    ]
    mock_instance.put.return_value = _mock_response(201, {
        "content": {"sha": "new-sha"},
        "commit": {"html_url": "https://github.com/owner/repo/commit/new-sha"},
    })
    result = commit_changes("owner", "repo", "new.py", "Add new file", "content", "main")
    assert result["commit_sha"] == "new-sha"


@patch("src.server.httpx.Client")
def test_commit_changes_existing_file(mock_client):
    from src.server import commit_changes
    mock_instance = mock_client.return_value.__enter__.return_value
    mock_instance.get.return_value = _mock_response(200, {
        "sha": "existing-sha",
    })
    mock_instance.put.return_value = _mock_response(200, {
        "content": {"sha": "updated-sha"},
        "commit": {"html_url": "https://github.com/owner/repo/commit/updated-sha"},
    })
    result = commit_changes("owner", "repo", "existing.py", "Update file", "new content", "main")
    assert result["commit_sha"] == "updated-sha"


def test_commit_changes_blocked_by_approval():
    from src.server import commit_changes
    os.environ["APPROVAL_REQUIRED"] = "true"
    try:
        with pytest.raises(PermissionError, match="explicit approval"):
            commit_changes("owner", "repo", "f.py", "msg", "content", "main")
    finally:
        os.environ["APPROVAL_REQUIRED"] = "false"
