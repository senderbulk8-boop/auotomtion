from __future__ import annotations

from typing import Any

import requests

from .config import Settings


def fetch_serp_competitors(settings: Settings, keyword: str, limit: int = 10) -> dict[str, Any]:
    if not settings.serp_api_key:
        raise ValueError("SERP_API_KEY is required for SERP analysis.")

    params = {
        "api_key": settings.serp_api_key,
        "engine": "google",
        "q": keyword,
        "num": limit,
        "hl": "en",
        "google_domain": "google.com",
    }
    response = requests.get("https://serpapi.com/search.json", params=params, timeout=60)
    response.raise_for_status()

    data = response.json()
    organic_results = data.get("organic_results", [])[:limit]
    parsed_results: list[dict[str, Any]] = []
    your_rank: int | None = None

    for idx, item in enumerate(organic_results, start=1):
        link = item.get("link", "")
        title = item.get("title", "")
        snippet = item.get("snippet", "")
        parsed_results.append(
            {
                "rank": idx,
                "title": title,
                "url": link,
                "snippet": snippet,
            }
        )
        if settings.site_url.rstrip("/") in link and your_rank is None:
            your_rank = idx

    return {
        "keyword": keyword,
        "your_rank": your_rank,
        "top_results": parsed_results,
    }
