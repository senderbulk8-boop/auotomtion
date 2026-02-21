from __future__ import annotations

from typing import Any


def build_markdown_report(report: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# SEO Automation Report")
    lines.append("")
    lines.append(f"- Site: {report['site']['site_url']}")
    lines.append(f"- Brand: {report['site']['brand_name']}")
    lines.append(f"- Article: {report['site']['article_url']}")
    lines.append(
        f"- Date range: {report['site']['start_date']} to {report['site']['end_date']}"
    )
    lines.append("")

    ga4_summary = report.get("ga4_summary", {})
    lines.append("## GA4 Highlights")
    for key, title in [
        ("traffic_wins", "Traffic wins"),
        ("traffic_losses", "Traffic losses"),
        ("optimization_priorities", "Optimization priorities"),
    ]:
        lines.append(f"### {title}")
        for bullet in ga4_summary.get(key, []):
            lines.append(f"- {bullet}")
        lines.append("")

    lines.append("## Keyword Opportunities")
    for item in report.get("keyword_analysis", [])[:10]:
        lines.append(f"### {item['keyword']} (Intent: {item['analysis'].get('intent', 'n/a')})")
        lines.append(f"- Your rank: {item['serp'].get('your_rank', 'not in top 10')}")
        lines.append(
            f"- Snippet opportunities: {', '.join(item['analysis'].get('snippet_opportunities', []))}"
        )
        lines.append(
            f"- PAA opportunities: {', '.join(item['analysis'].get('paa_opportunities', []))}"
        )
        lines.append("")

    if report.get("keyword_analysis"):
        first = report["keyword_analysis"][0]["analysis"]
        lines.append("## Rewrite Draft")
        lines.append(first.get("rewrite_draft_markdown", ""))

    return "\n".join(lines).strip() + "\n"
