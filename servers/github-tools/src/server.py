import base64
import logging
import os
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP

logger = logging.getLogger("github-tools")

mcp = FastMCP(
    "github-tools",
    instructions="Inspect and manage GitHub repositories via the GitHub REST API.",
)

GITHUB_API_BASE = "https://api.github.com"


def _get_token() -> str:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN environment variable is not set")
    return token


def _get_headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {_get_token()}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-tools-mcp-server",
    }


def _handle_response(response: httpx.Response) -> Any:
    if response.status_code == 401:
        raise PermissionError("GitHub authentication failed: invalid or expired token")
    if response.status_code == 403:
        raise PermissionError("GitHub access forbidden: token lacks required permissions")
    if response.status_code == 404:
        raise FileNotFoundError(f"GitHub resource not found: {response.url}")
    response.raise_for_status()
    return response.json()


@mcp.tool()
def list_repos(owner: str) -> list[dict]:
    """List repositories for a user or organization."""
    url = f"{GITHUB_API_BASE}/users/{owner}/repos"
    with httpx.Client() as client:
        resp = client.get(url, headers=_get_headers())
        data = _handle_response(resp)
    return [
        {
            "name": r["name"],
            "description": r.get("description"),
            "url": r["html_url"],
            "language": r.get("language"),
            "stars": r.get("stargazers_count", 0),
            "forks": r.get("forks_count", 0),
            "private": r.get("private", False),
        }
        for r in data
    ]


@mcp.tool()
def read_repo_file(owner: str, repo: str, path: str, ref: str = "main") -> dict:
    """Read a file from a repository."""
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents/{path}"
    params = {"ref": ref}
    with httpx.Client() as client:
        resp = client.get(url, headers=_get_headers(), params=params)
        data = _handle_response(resp)
    content = base64.b64decode(data["content"]).decode("utf-8")
    return {
        "content": content,
        "name": data["name"],
        "path": data["path"],
        "sha": data["sha"],
        "size": data["size"],
        "encoding": data.get("encoding"),
        "html_url": data.get("html_url"),
    }


@mcp.tool()
def search_repo(owner: str, repo: str, query: str) -> list[dict]:
    """Search within a repository for code matching a query."""
    q = f"{query} repo:{owner}/{repo}"
    with httpx.Client() as client:
        resp = client.get(
            f"{GITHUB_API_BASE}/search/code",
            headers=_get_headers(),
            params={"q": q, "per_page": 30},
        )
        data = _handle_response(resp)
    return [
        {
            "file_path": item["path"],
            "html_url": item["html_url"],
            "repo": item["repository"]["full_name"],
        }
        for item in data.get("items", [])
    ]


@mcp.tool()
def create_branch(owner: str, repo: str, branch_name: str, base_branch: str = "main") -> dict:
    """Create a new branch from an existing base branch."""
    with httpx.Client() as client:
        ref_resp = client.get(
            f"{GITHUB_API_BASE}/repos/{owner}/{repo}/git/ref/heads/{base_branch}",
            headers=_get_headers(),
        )
        ref_data = _handle_response(ref_resp)
        sha = ref_data["object"]["sha"]
        create_resp = client.post(
            f"{GITHUB_API_BASE}/repos/{owner}/{repo}/git/refs",
            headers=_get_headers(),
            json={"ref": f"refs/heads/{branch_name}", "sha": sha},
        )
        result = _handle_response(create_resp)
    return {
        "ref": result["ref"],
        "sha": result["object"]["sha"],
        "url": result["url"],
    }


@mcp.tool()
def create_issue(
    owner: str,
    repo: str,
    title: str,
    body: str,
    labels: list[str] | None = None,
) -> dict:
    """Create an issue in a repository."""
    payload: dict[str, Any] = {"title": title, "body": body}
    if labels:
        payload["labels"] = labels
    with httpx.Client() as client:
        resp = client.post(
            f"{GITHUB_API_BASE}/repos/{owner}/{repo}/issues",
            headers=_get_headers(),
            json=payload,
        )
        data = _handle_response(resp)
    return {
        "issue_number": data["number"],
        "issue_url": data["html_url"],
    }


@mcp.tool()
def create_pull_request(
    owner: str,
    repo: str,
    title: str,
    body: str,
    head: str,
    base: str,
) -> dict:
    """Create a pull request."""
    payload = {"title": title, "body": body, "head": head, "base": base}
    with httpx.Client() as client:
        resp = client.post(
            f"{GITHUB_API_BASE}/repos/{owner}/{repo}/pulls",
            headers=_get_headers(),
            json=payload,
        )
        data = _handle_response(resp)
    return {
        "pr_number": data["number"],
        "pr_url": data["html_url"],
    }


@mcp.tool()
def read_issues(
    owner: str,
    repo: str,
    state: str = "open",
    labels: str | None = None,
) -> list[dict]:
    """List issues for a repository."""
    params: dict[str, Any] = {"state": state, "per_page": 50}
    if labels:
        params["labels"] = labels
    with httpx.Client() as client:
        resp = client.get(
            f"{GITHUB_API_BASE}/repos/{owner}/{repo}/issues",
            headers=_get_headers(),
            params=params,
        )
        data = _handle_response(resp)
    return [
        {
            "number": i["number"],
            "title": i["title"],
            "state": i["state"],
            "body": i.get("body"),
            "html_url": i["html_url"],
            "labels": [l["name"] for l in i.get("labels", [])],
            "created_at": i.get("created_at"),
            "updated_at": i.get("updated_at"),
        }
        for i in data
    ]


@mcp.tool()
def read_pull_requests(owner: str, repo: str, state: str = "open") -> list[dict]:
    """List pull requests for a repository."""
    with httpx.Client() as client:
        resp = client.get(
            f"{GITHUB_API_BASE}/repos/{owner}/{repo}/pulls",
            headers=_get_headers(),
            params={"state": state, "per_page": 50},
        )
        data = _handle_response(resp)
    return [
        {
            "number": pr["number"],
            "title": pr["title"],
            "state": pr["state"],
            "body": pr.get("body"),
            "html_url": pr["html_url"],
            "head": pr["head"]["ref"],
            "base": pr["base"]["ref"],
            "created_at": pr.get("created_at"),
            "updated_at": pr.get("updated_at"),
            "draft": pr.get("draft", False),
        }
        for pr in data
    ]


@mcp.tool()
def commit_changes(
    owner: str,
    repo: str,
    path: str,
    message: str,
    content: str,
    branch: str,
) -> dict:
    """Commit changes to a file in a repository. DANGEROUS: requires explicit approval."""
    approval_required = os.environ.get("APPROVAL_REQUIRED", "true").lower()
    if approval_required == "true":
        raise PermissionError(
            "commit_changes requires explicit approval. "
            "Set APPROVAL_REQUIRED=false to allow this operation."
        )
    with httpx.Client() as client:
        get_resp = client.get(
            f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents/{path}",
            headers=_get_headers(),
            params={"ref": branch},
        )
        if get_resp.status_code == 200:
            existing = get_resp.json()
            sha = existing["sha"]
        elif get_resp.status_code == 404:
            sha = None
        else:
            _handle_response(get_resp)
            return {}
    encoded = base64.b64encode(content.encode("utf-8")).decode("utf-8")
    payload: dict[str, Any] = {
        "message": message,
        "content": encoded,
        "branch": branch,
    }
    if sha:
        payload["sha"] = sha
    with httpx.Client() as client:
        put_resp = client.put(
            f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents/{path}",
            headers=_get_headers(),
            json=payload,
        )
        data = _handle_response(put_resp)
    return {
        "commit_sha": data["content"]["sha"],
        "commit_url": data["commit"]["html_url"],
    }


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
