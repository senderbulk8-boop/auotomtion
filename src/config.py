from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import date, timedelta

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None
    serp_api_key: str | None
    google_service_account_json: str | None
    ga4_property_id: str | None
    gsc_property: str | None
    site_url: str
    brand_name: str
    article_url: str
    start_date: str
    end_date: str
    openai_model: str
    openai_timeout: int
    top_keywords: int
    output_dir: str = "output"


REQUIRED_FOR_FULL_RUN = [
    "SERP_API_KEY",
    "GOOGLE_SERVICE_ACCOUNT_JSON",
    "GA4_PROPERTY_ID",
    "GSC_PROPERTY",
]


def _default_dates() -> tuple[str, str]:
    end = date.today() - timedelta(days=1)
    start = end - timedelta(days=29)
    return start.isoformat(), end.isoformat()


def _must_int(name: str, default: int) -> int:
    val = os.getenv(name, str(default)).strip()
    try:
        return int(val)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer, got: {val}") from exc


def load_settings() -> Settings:
    load_dotenv()
    start_default, end_default = _default_dates()

    settings = Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        serp_api_key=os.getenv("SERP_API_KEY"),
        google_service_account_json=os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON"),
        ga4_property_id=os.getenv("GA4_PROPERTY_ID"),
        gsc_property=os.getenv("GSC_PROPERTY"),
        site_url=os.getenv("SITE_URL", "https://yourdomain.com").strip(),
        brand_name=os.getenv("BRAND_NAME", "Your Brand").strip(),
        article_url=os.getenv(
            "ARTICLE_URL", "https://yourdomain.com/blog/your-article"
        ).strip(),
        start_date=os.getenv("START_DATE", start_default).strip(),
        end_date=os.getenv("END_DATE", end_default).strip(),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip(),
        openai_timeout=_must_int("OPENAI_TIMEOUT", 60),
        top_keywords=_must_int("TOP_KEYWORDS", 20),
    )

    if settings.google_service_account_json:
        try:
            json.loads(settings.google_service_account_json)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "GOOGLE_SERVICE_ACCOUNT_JSON must be valid JSON content."
            ) from exc

    return settings


def missing_required_settings(settings: Settings) -> list[str]:
    missing = []
    env_map = {
        "SERP_API_KEY": settings.serp_api_key,
        "GOOGLE_SERVICE_ACCOUNT_JSON": settings.google_service_account_json,
        "GA4_PROPERTY_ID": settings.ga4_property_id,
        "GSC_PROPERTY": settings.gsc_property,
    }
    for key in REQUIRED_FOR_FULL_RUN:
        if not env_map[key]:
            missing.append(key)
    return missing
