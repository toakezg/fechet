from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from html import unescape
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen


API_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/{title}"
SEARCH_URL = "https://en.wikipedia.org/w/api.php"
USER_AGENT = "wikifetch/0.1 (+local project CLI)"


class WikiFetchError(Exception):
    """Raised when the Wikipedia request fails."""


@dataclass
class SearchMatch:
    title: str
    description: str
    url: str


@dataclass
class TopicSummary:
    query: str
    page_title: str
    summary: str
    url: str
    source: str
    fetched_at: str
    description: str = ""
    search_matches: list[SearchMatch] | None = None

    def to_record(self) -> dict[str, str]:
        return {
            "query": self.query,
            "page_title": self.page_title,
            "summary": self.summary,
            "url": self.url,
            "source": self.source,
            "fetched_at": self.fetched_at,
            "description": self.description,
        }


def fetch_topic_summary(query: str) -> TopicSummary:
    resolved_topic = resolve_topic(query)
    summary = _fetch_summary_for_title(resolved_topic.query, resolved_topic.page_title)
    summary.search_matches = resolved_topic.search_matches
    return summary


@dataclass
class ResolvedTopic:
    query: str
    page_title: str
    search_matches: list[SearchMatch]


def resolve_topic(query: str) -> ResolvedTopic:
    normalized_query = query.strip()
    if not normalized_query:
        raise WikiFetchError("Query cannot be empty.")

    search_matches = search_topics(normalized_query)
    page_query = search_matches[0].title if search_matches else normalized_query
    return ResolvedTopic(
        query=normalized_query,
        page_title=page_query,
        search_matches=search_matches,
    )


def fetch_related_titles(query: str, limit: int = 10) -> list[str]:
    resolved_topic = resolve_topic(query)
    if limit < 1:
        raise WikiFetchError("Related title limit must be at least 1.")

    params = urlencode(
        {
            "action": "query",
            "format": "json",
            "titles": resolved_topic.page_title,
            "prop": "links",
            "plnamespace": 0,
            "pllimit": min(max(limit * 2, 10), 500),
        }
    )
    request = Request(
        f"{SEARCH_URL}?{params}",
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )

    try:
        with urlopen(request, timeout=20) as response:
            payload = _load_json_response(response)
    except HTTPError as exc:
        raise WikiFetchError(f"Related-title request failed with HTTP {exc.code}.") from exc
    except URLError as exc:
        raise WikiFetchError(f"Network error while fetching related titles: {exc.reason}.") from exc

    pages = payload.get("query", {}).get("pages", {})
    titles: list[str] = []
    seen: set[str] = set()
    for page in pages.values():
        for link in page.get("links", []):
            title = str(link.get("title", "")).strip()
            if not title or title in seen:
                continue
            seen.add(title)
            titles.append(title)
            if len(titles) >= limit:
                return titles

    return titles


def search_topics(query: str, limit: int = 5) -> list[SearchMatch]:
    params = urlencode(
        {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "srlimit": limit,
            "utf8": 1,
            "format": "json",
        }
    )
    request = Request(
        f"{SEARCH_URL}?{params}",
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )

    try:
        with urlopen(request, timeout=20) as response:
            payload = _load_json_response(response)
    except (HTTPError, URLError):
        return []

    search_results = payload.get("query", {}).get("search", [])

    matches: list[SearchMatch] = []
    for result in search_results:
        title = str(result.get("title", "")).strip()
        if not title:
            continue
        matches.append(
            SearchMatch(
                title=title,
                description=_clean_snippet(str(result.get("snippet", ""))),
                url=f"https://en.wikipedia.org/wiki/{quote(title.replace(' ', '_'))}",
            )
        )
    return matches


def _fetch_summary_for_title(original_query: str, page_query: str) -> TopicSummary:
    normalized_page_query = page_query.strip()

    request = Request(
        API_URL.format(title=quote(normalized_page_query.replace(" ", "_"))),
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )

    try:
        with urlopen(request, timeout=20) as response:
            payload = _load_json_response(response)
    except HTTPError as exc:
        if exc.code == 404:
            raise WikiFetchError(f"No Wikipedia page found for '{original_query}'.") from exc
        raise WikiFetchError(f"Wikipedia request failed with HTTP {exc.code}.") from exc
    except URLError as exc:
        raise WikiFetchError(f"Network error while contacting Wikipedia: {exc.reason}.") from exc

    return TopicSummary(
        query=original_query,
        page_title=str(payload.get("title", normalized_page_query)),
        summary=_extract_summary(payload),
        url=_extract_url(payload),
        source="wikipedia",
        fetched_at=datetime.now(timezone.utc).isoformat(),
        description=str(payload.get("description", "")),
    )


def _extract_summary(payload: dict[str, Any]) -> str:
    summary = str(payload.get("extract", "")).strip()
    if summary:
        return summary
    raise WikiFetchError("Wikipedia returned a page without a summary.")


def _extract_url(payload: dict[str, Any]) -> str:
    content_urls = payload.get("content_urls", {})
    desktop = content_urls.get("desktop", {})
    page_url = str(desktop.get("page", "")).strip()
    if page_url:
        return page_url
    raise WikiFetchError("Wikipedia returned a page without a URL.")


def _clean_snippet(snippet: str) -> str:
    plain_text = re.sub(r"<[^>]+>", "", snippet)
    return unescape(plain_text).strip()


def _load_json_response(response: Any) -> dict[str, Any]:
    return json.loads(response.read().decode("utf-8"))
