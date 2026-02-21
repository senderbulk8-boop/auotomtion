from __future__ import annotations

from typing import Any

from .config import Settings, missing_required_settings
from .ga4 import fetch_ga4_top_pages
from .gsc import fetch_gsc_query_page_data
from .llm import keyword_llm_analysis, summarize_ga4_with_llm
from .report import build_markdown_report
from .scoring import score_keywords
from .serp import fetch_serp_competitors
from .utils import ensure_dir, write_json, write_markdown


def run_pipeline(settings: Settings) -> dict[str, Any]:
    missing = missing_required_settings(settings)
    if missing:
        raise ValueError(
            "Missing required settings for full SEO pipeline: " + ", ".join(missing)
        )

    output_dir = ensure_dir(settings.output_dir)
    datasets_dir = ensure_dir(output_dir / "datasets")

    ga4_rows = fetch_ga4_top_pages(settings)
    write_json(datasets_dir / "ga4_top_pages.json", ga4_rows)

    ga4_summary = summarize_ga4_with_llm(settings, ga4_rows)

    gsc_rows = fetch_gsc_query_page_data(settings)
    scored_keywords = score_keywords(gsc_rows)
    write_json(datasets_dir / "gsc_keywords.json", scored_keywords)

    keyword_analysis = []
    for item in scored_keywords[: settings.top_keywords]:
        keyword = item["keyword"]
        serp_data = fetch_serp_competitors(settings, keyword, limit=10)
        analysis = keyword_llm_analysis(settings, keyword, settings.article_url, serp_data)
        keyword_analysis.append(
            {
                "keyword": keyword,
                "metrics": item,
                "serp": serp_data,
                "analysis": analysis,
            }
        )

    faq_jsonld = (
        keyword_analysis[0]["analysis"].get("faq_jsonld", {"@type": "FAQPage", "mainEntity": []})
        if keyword_analysis
        else {"@type": "FAQPage", "mainEntity": []}
    )

    report_json = {
        "site": {
            "site_url": settings.site_url,
            "brand_name": settings.brand_name,
            "article_url": settings.article_url,
            "start_date": settings.start_date,
            "end_date": settings.end_date,
        },
        "ga4_summary": ga4_summary,
        "keyword_analysis": keyword_analysis,
    }

    report_md = build_markdown_report(report_json)

    write_json(output_dir / "report.json", report_json)
    write_markdown(output_dir / "report.md", report_md)
    write_json(output_dir / "faq.jsonld.json", faq_jsonld)

    return report_json
