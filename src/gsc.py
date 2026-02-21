from __future__ import annotations

import json
from datetime import datetime
from typing import Any

import requests
from google.auth.transport.requests import Request
from google.oauth2 import service_account

from .config import Settings


GOOGLE_READONLY_SCOPES = [
    "https://www.googleapis.com/auth/analytics.readonly",
    "https://www.googleapis.com/auth/webmasters.readonly",
]


def build_google_access_token(settings: Settings) -> str:
    if not settings.google_service_account_json:
        raise ValueError("GOOGLE_SERVICE_ACCOUNT_JSON is required.")

    info = json.loads(settings.google_service_account_json)
    creds = service_account.Credentials.from_service_account_info(
        info, scopes=GOOGLE_READONLY_SCOPES
    )
    creds.refresh(Request())
    if not creds.token:
        raise RuntimeError("Failed to create Google OAuth token from service account.")
    return creds.token


def _to_ymd(date_str: str) -> str:
    datetime.strptime(date_str, "%Y-%m-%d")
    return date_str


def fetch_gsc_query_page_data(settings: Settings) -> list[dict[str, Any]]:
    token = build_google_access_token(settings)
    start_date = _to_ymd(settings.start_date)
    end_date = _to_ymd(settings.end_date)

    endpoint = (
        f"https://searchconsole.googleapis.com/webmasters/v3/sites/"
        f"{requests.utils.quote(settings.gsc_property or '', safe='')}/searchAnalytics/query"
    )
    payload = {
        "startDate": start_date,
        "endDate": end_date,
        "dimensions": ["query", "page"],
        "rowLimit": 5000,
        "startRow": 0,
    }

    response = requests.post(
        endpoint,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=payload,
        timeout=60,
    )
    response.raise_for_status()
    data = response.json()

    dedupe: dict[str, dict[str, Any]] = {}
    for row in data.get("rows", []):
        keys = row.get("keys", [])
        if len(keys) < 2:
            continue
        keyword, page = keys[0], keys[1]
        record = {
            "keyword": keyword,
            "page": page,
            "clicks": float(row.get("clicks", 0)),
            "impressions": float(row.get("impressions", 0)),
            "ctr": float(row.get("ctr", 0)),
            "position": float(row.get("position", 0)),
        }
        current = dedupe.get(keyword)
        if not current or record["impressions"] > current["impressions"]:
            dedupe[keyword] = record

    rows = list(dedupe.values())
    rows.sort(key=lambda x: x["impressions"], reverse=True)
    return rows
