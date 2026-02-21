from __future__ import annotations

from typing import Any

import requests

from .config import Settings
from .gsc import build_google_access_token


GA4_ENDPOINT_TEMPLATE = (
    "https://analyticsdata.googleapis.com/v1beta/properties/{property_id}:runReport"
)


def fetch_ga4_top_pages(settings: Settings) -> list[dict[str, Any]]:
    token = build_google_access_token(settings)
    endpoint = GA4_ENDPOINT_TEMPLATE.format(property_id=settings.ga4_property_id)
    payload = {
        "dateRanges": [{"startDate": settings.start_date, "endDate": settings.end_date}],
        "dimensions": [{"name": "pagePath"}],
        "metrics": [
            {"name": "sessions"},
            {"name": "totalUsers"},
            {"name": "engagementRate"},
            {"name": "averageSessionDuration"},
        ],
        "orderBys": [{"metric": {"metricName": "sessions"}, "desc": True}],
        "limit": 100,
    }
    response = requests.post(
        endpoint,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=payload,
        timeout=60,
    )
    response.raise_for_status()
    data = response.json()

    rows: list[dict[str, Any]] = []
    for row in data.get("rows", []):
        dims = row.get("dimensionValues", [])
        metrics = row.get("metricValues", [])
        if not dims or len(metrics) < 4:
            continue
        rows.append(
            {
                "pagePath": dims[0].get("value", ""),
                "sessions": int(float(metrics[0].get("value", 0))),
                "totalUsers": int(float(metrics[1].get("value", 0))),
                "engagementRate": float(metrics[2].get("value", 0)),
                "averageSessionDuration": float(metrics[3].get("value", 0)),
            }
        )

    rows.sort(key=lambda x: x["sessions"], reverse=True)
    return rows
