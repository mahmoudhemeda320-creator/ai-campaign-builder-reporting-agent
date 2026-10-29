# AI Campaign Builder & Reporting Agent

A starter web dashboard for Meta Ads campaign planning and performance reporting.

## Current MVP

- Campaign brief form with basic validation and a draft campaign structure.
- CSV/XLSX upload and column normalization.
- Deterministic KPI calculations when source fields exist.
- Data-quality warnings and Markdown/CSV downloads.
- Meta API configuration-status panel.
- Unit tests for KPI calculations and missing-data behavior.

## Important limitations

- **No live Meta API calls are implemented yet.**
- **No campaigns are created, published, paused, or modified.**
- OpenAI generation is not wired in yet; current planning output is a deterministic template.
- Treat all campaign structures as drafts requiring human review.
- Currency, timezone, attribution window, and Results definitions must be verified from the export.

## Run locally

Requires Python 3.11+ recommended.

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Run tests

```bash
pytest -q
```

## Configuration

Copy `.env.example` to `.env` only for local configuration. Do not commit `.env`.
The Meta variables are status placeholders only until the read-only adapter is implemented.
Use a secret manager/environment variables in deployed environments.

## Architecture

- `app.py`: Streamlit web dashboard.
- `analytics.py`: normalization, quality checks, deterministic KPI calculations.
- `reporting.py`: Markdown report builder.
- `meta_client.py`: intentionally incomplete read-only Meta adapter scaffold.
- `tests/`: unit tests.

## Roadmap

1. Harden and test the CSV/XLSX MVP.
2. Add a documented Meta Marketing API read-only adapter with least-privilege permissions.
3. Add OpenAI Responses API integration for campaign brief interpretation and evidence-grounded narrative.
4. Add structured campaign draft generation and explicit review/approval screen.
5. Only later, implement campaign creation as paused objects if supported, then publishing behind separate confirmation and budget limits.