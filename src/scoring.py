from __future__ import annotations

from typing import Any


def score_keyword_priority(keyword_record: dict[str, Any]) -> float:
    impressions = float(keyword_record.get("impressions", 0))
    clicks = float(keyword_record.get("clicks", 0))
    position = float(keyword_record.get("position", 100))

    visibility_gap = max(position - 3.0, 0)
    opportunity = impressions * (1.0 - min(clicks / max(impressions, 1.0), 1.0))
    return round(opportunity + visibility_gap * 10.0, 2)


def score_keywords(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    scored = []
    for record in records:
        enriched = {**record, "priorityScore": score_keyword_priority(record)}
        scored.append(enriched)
    scored.sort(key=lambda r: r["priorityScore"], reverse=True)
    return scored
