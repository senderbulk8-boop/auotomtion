from __future__ import annotations

import json
from typing import Any

import requests

from .config import Settings
from .faq import to_faq_jsonld


def _openai_chat(settings: Settings, prompt: str) -> str:
    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY is required for LLM analysis.")

    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {settings.openai_api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": settings.openai_model,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": "You are a senior SEO strategist and technical writer."},
                {"role": "user", "content": prompt},
            ],
        },
        timeout=settings.openai_timeout,
    )
    response.raise_for_status()
    payload = response.json()
    return payload["choices"][0]["message"]["content"]


def summarize_ga4_with_llm(settings: Settings, ga4_rows: list[dict[str, Any]]) -> dict[str, Any]:
    top_rows = ga4_rows[:15]
    prompt = (
        "Analyze GA4 top pages and provide JSON with keys: traffic_wins, traffic_losses, optimization_priorities. "
        "Each key should be an array of concise bullet strings. Data:\n"
        + json.dumps(top_rows, indent=2)
    )
    try:
        text = _openai_chat(settings, prompt)
        return json.loads(text)
    except Exception:
        return {
            "traffic_wins": ["Top pages by sessions are attracting strong traffic and should be protected."],
            "traffic_losses": ["Lower-engagement pages likely need intent alignment and content refresh."],
            "optimization_priorities": ["Improve internal links and update metadata on declining pages."],
        }


def keyword_llm_analysis(
    settings: Settings, keyword: str, article_url: str, serp_results: dict[str, Any]
) -> dict[str, Any]:
    prompt = f"""
Return valid JSON only for keyword analysis.
Keyword: {keyword}
Article URL: {article_url}
SERP top results: {json.dumps(serp_results.get('top_results', []), indent=2)}
Required keys:
- intent (informational|commercial|transactional|navigational)
- related_keywords (array of strings)
- entities (array of strings)
- snippet_opportunities (array of strings)
- paa_opportunities (array of strings)
- faqs (array with exactly 15 strings)
- keyword_insertion_plan (array of strings)
- rewrite_draft_markdown (markdown string with headings, improved intro, FAQ section, meta title options, meta description options)
"""
    try:
        raw = _openai_chat(settings, prompt)
        data = json.loads(raw)
    except Exception:
        data = {
            "intent": "informational",
            "related_keywords": [f"{keyword} tips", f"best {keyword}"],
            "entities": [settings.brand_name, "search intent", "SERP"],
            "snippet_opportunities": ["Add concise definition paragraph near top."],
            "paa_opportunities": ["Answer top user questions directly under H2 headings."],
            "faqs": [f"What should I know about {keyword}?" for _ in range(15)],
            "keyword_insertion_plan": ["Place keyword in H1, intro, one H2, and conclusion naturally."],
            "rewrite_draft_markdown": (
                f"# Optimized Draft for {keyword}\n\n"
                "## Improved Introduction\n"
                f"This guide explains {keyword} with practical steps and examples.\n\n"
                "## Core Sections\n- Add benefit-focused subheadings\n- Include supporting entities\n\n"
                "## FAQ\n- Include top questions users ask\n\n"
                "## Meta Title Options\n1. ...\n2. ...\n\n"
                "## Meta Description Options\n1. ...\n2. ...\n"
            ),
        }

    faqs = data.get("faqs", [])[:15]
    data["faq_jsonld"] = to_faq_jsonld(faqs, settings.brand_name)
    return data
