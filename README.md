# SEO Automation Pipeline

Production-ready Python 3.11 project that automates SEO intelligence for:
- GA4 page performance (last 30 days)
- Google Search Console query/page metrics
- SERP competitor analysis (top 20 keywords, top 10 results each)
- LLM-driven intent, clustering, FAQ schema, and rewrite draft
- Weekly GitHub Actions execution with artifact upload

Default placeholders:
- Site URL: `https://yourdomain.com`
- Brand Name: `Your Brand`
- Primary Article URL: `https://yourdomain.com/blog/your-article`

## Repository Structure

```text
README.md
requirements.txt
.gitignore
.env.example

src/
  main.py
  config.py
  ga4.py
  gsc.py
  serp.py
  llm.py
  pipeline.py
  scoring.py
  faq.py
  report.py
  utils.py

.github/workflows/seo_automation.yml
```

## Required GitHub Secrets

Configure these in **Settings → Secrets and variables → Actions**:

- `OPENAI_API_KEY`
- `SERP_API_KEY`
- `GOOGLE_SERVICE_ACCOUNT_JSON` (raw JSON string, single line)
- `GA4_PROPERTY_ID`
- `GSC_PROPERTY`

## Optional Variables (GitHub Variables or local env)

- `SITE_URL`
- `BRAND_NAME`
- `ARTICLE_URL`
- `START_DATE` (YYYY-MM-DD)
- `END_DATE` (YYYY-MM-DD)
- `OPENAI_MODEL`

## Setup (Local)

1. Create and activate a virtual environment:
   ```bash
   python3.11 -m venv .venv
   source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure environment variables:
   ```bash
   cp .env.example .env
   ```
   Fill all required values in `.env`.

## Run Locally

```bash
python -m src.main
```

## Output Files

The pipeline generates:

```text
output/
  report.md
  report.json
  faq.jsonld.json
  datasets/
    ga4_top_pages.json
    gsc_keywords.json
```

## What the Pipeline Produces

- **SEO performance report** with GA4 + GSC + SERP + LLM insights
- **Competitor gap analysis** per keyword using SERP top results
- **Keyword clustering/intent signals** via LLM output
- **FAQ schema** as `FAQPage` JSON-LD
- **Rewrite draft** in Markdown with headings, improved intro, FAQs, and meta options
- **Weekly automation** via GitHub Actions (`workflow_dispatch` + Monday cron)

## Google API Notes

- Uses a service account JSON from environment variable.
- Uses read-only scopes:
  - `https://www.googleapis.com/auth/analytics.readonly`
  - `https://www.googleapis.com/auth/webmasters.readonly`
- Ensure the service account has access to both GA4 property and Search Console property.
