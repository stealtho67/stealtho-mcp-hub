import json
import os
import re
import time
from datetime import datetime
from typing import Optional
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup
from mcp.server.fastmcp import FastMCP

USER_AGENT = "StealthO-MCP-Research/1.0"
DEFAULT_SEARCH_URL = "https://html.duckduckgo.com/html/"
RATE_LIMIT = 20
RATE_WINDOW = 60


class TokenBucket:
    def __init__(self, rate: int, per: int):
        self.rate = rate
        self.per = per
        self.tokens = float(rate)
        self.last_refill = time.monotonic()

    def consume(self) -> bool:
        now = time.monotonic()
        elapsed = now - self.last_refill
        self.tokens = min(self.rate, self.tokens + elapsed * (self.rate / self.per))
        self.last_refill = now
        if self.tokens >= 1.0:
            self.tokens -= 1.0
            return True
        return False


_bucket = TokenBucket(RATE_LIMIT, RATE_WINDOW)
mcp = FastMCP("web-research")


def validate_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(
            f"Invalid URL scheme: '{parsed.scheme}'. Only http and https are allowed."
        )
    if not parsed.netloc:
        raise ValueError("URL must include a hostname.")
    return url


def check_rate_limit() -> None:
    if not _bucket.consume():
        raise ValueError(
            f"Rate limit exceeded: maximum {RATE_LIMIT} requests per {RATE_WINDOW} seconds. "
            "Please wait before sending another request."
        )


def _safe_filename(title: str, max_len: int = 50) -> str:
    return re.sub(r"[^\w\-_]", "_", title)[:max_len]


async def _fetch(
    url: str,
    max_length: int = 10000,
    follow_redirects: bool = True,
) -> dict:
    validate_url(url)
    check_rate_limit()
    async with httpx.AsyncClient(
        timeout=30.0, follow_redirects=follow_redirects
    ) as client:
        resp = await client.get(url, headers={"User-Agent": USER_AGENT})
        resp.raise_for_status()
        content = resp.text[:max_length]
        return {
            "url": str(resp.url),
            "content": content,
            "content_type": resp.headers.get("content-type", ""),
        }


@mcp.tool()
async def search_web(query: str, max_results: int = 5) -> list[dict]:
    """Search the web using DuckDuckGo. Returns an array of results with title, url, and snippet."""
    if not query or not query.strip():
        return []
    check_rate_limit()
    results: list[dict] = []
    async with httpx.AsyncClient(
        timeout=30.0, follow_redirects=True
    ) as client:
        try:
            resp = await client.post(
                DEFAULT_SEARCH_URL,
                data={"q": query},
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept": "text/html,application/xhtml+xml",
                    "Accept-Language": "en-US,en;q=0.5",
                },
            )
            resp.raise_for_status()
        except httpx.HTTPError as e:
            return [{"title": f"Search request failed: {e}", "url": "", "snippet": ""}]
        soup = BeautifulSoup(resp.text, "html.parser")
        for i, result in enumerate(soup.select(".result")):
            if i >= max_results:
                break
            title_el = result.select_one(".result__title a")
            snippet_el = result.select_one(".result__snippet")
            if title_el:
                href = title_el.get("href", "")
                results.append(
                    {
                        "title": title_el.get_text(strip=True),
                        "url": href,
                        "snippet": (
                            snippet_el.get_text(strip=True) if snippet_el else ""
                        ),
                    }
                )
        if not results:
            for i, link in enumerate(soup.select("a[href^='http']")):
                if i >= max_results:
                    break
                parent = link.find_parent()
                snippet = (
                    parent.get_text(strip=True, separator=" ")[:300]
                    if parent
                    else ""
                )
                results.append(
                    {
                        "title": link.get_text(strip=True) or "Untitled",
                        "url": link.get("href", ""),
                        "snippet": snippet,
                    }
                )
    return results


@mcp.tool()
async def fetch_url(url: str, max_length: int = 10000) -> dict:
    """Fetch and return the content of a URL. Returns the URL, content text, and content type."""
    return await _fetch(url, max_length)


@mcp.tool()
async def summarize_page(url: str, max_sentences: int = 20) -> dict:
    """Fetch a page and extract meaningful text content as a summary with title and word count."""
    check_rate_limit()
    validate_url(url)
    async with httpx.AsyncClient(
        timeout=30.0, follow_redirects=True
    ) as client:
        try:
            resp = await client.get(url, headers={"User-Agent": USER_AGENT})
            resp.raise_for_status()
        except httpx.HTTPError as e:
            return {"title": "", "summary": f"Failed to fetch page: {e}", "word_count": 0}
        soup = BeautifulSoup(resp.text, "html.parser")
        title = soup.title.get_text(strip=True) if soup.title else ""
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()
        text = soup.get_text(separator=" ", strip=True)
        text = re.sub(r"\s+", " ", text)
        sentences = re.split(r"(?<=[.!?])\s+", text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
        summary = " ".join(sentences[:max_sentences])
        word_count = len(summary.split())
        return {"title": title, "summary": summary, "word_count": word_count}


@mcp.tool()
async def extract_links(
    url: str, filter_domain: Optional[str] = None
) -> list[dict]:
    """Extract all links from a page. Optionally filter by domain. Returns text, href, and whether the link is internal."""
    check_rate_limit()
    validate_url(url)
    async with httpx.AsyncClient(
        timeout=30.0, follow_redirects=True
    ) as client:
        try:
            resp = await client.get(url, headers={"User-Agent": USER_AGENT})
            resp.raise_for_status()
        except httpx.HTTPError as e:
            return []
        soup = BeautifulSoup(resp.text, "html.parser")
        base_url = str(resp.url)
        parsed_base = urlparse(base_url)
        links: list[dict] = []
        seen: set[str] = set()
        for a_tag in soup.find_all("a", href=True):
            href = a_tag["href"]
            full_url = urljoin(base_url, href)
            parsed = urlparse(full_url)
            if parsed.scheme not in ("http", "https"):
                continue
            normalized = parsed._replace(fragment="").geturl()
            if normalized in seen:
                continue
            seen.add(normalized)
            is_internal = parsed.netloc == parsed_base.netloc
            if filter_domain and filter_domain not in parsed.netloc:
                continue
            links.append(
                {
                    "text": a_tag.get_text(strip=True)[:200],
                    "href": normalized,
                    "is_internal": is_internal,
                }
            )
        return links


@mcp.tool()
async def save_research_report(
    title: str,
    url: str,
    findings: str,
    tags: Optional[list[str]] = None,
) -> dict:
    """Save research findings to the workspace directory as a JSON report with timestamp."""
    research_dir = "/workspace/research"
    os.makedirs(research_dir, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    safe_title = _safe_filename(title)
    filename = f"{timestamp}_{safe_title}.json"
    filepath = os.path.join(research_dir, filename)
    report = {
        "title": title,
        "url": url,
        "findings": findings,
        "tags": tags or [],
        "created_at": datetime.utcnow().isoformat(),
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    return {"saved_to": filepath, "filename": filename, "report": report}


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
