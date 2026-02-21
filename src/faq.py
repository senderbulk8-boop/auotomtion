from __future__ import annotations

from typing import Any


def to_faq_jsonld(questions: list[str], brand_name: str) -> dict[str, Any]:
    entities = []
    for q in questions:
        entities.append(
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f"{brand_name} recommends addressing this in the article with concise, factual guidance.",
                },
            }
        )
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": entities,
    }
