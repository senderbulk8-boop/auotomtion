from __future__ import annotations

import json
import sys

from .config import load_settings
from .pipeline import run_pipeline


def main() -> int:
    try:
        settings = load_settings()
        report = run_pipeline(settings)
        print(
            json.dumps(
                {
                    "status": "ok",
                    "keywords_analyzed": len(report.get("keyword_analysis", [])),
                    "output_dir": settings.output_dir,
                },
                indent=2,
            )
        )
        return 0
    except Exception as exc:
        print(f"Pipeline failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
