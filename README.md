# AI Campaign Builder & Reporting Agent

A Streamlit dashboard for Meta Ads campaign planning and performance reporting, with optional Claude AI assistance.

## Current MVP

- Campaign brief form with basic validation and a draft campaign structure.
- Optional Claude-generated campaign plan, triggered only when the user checks the AI option.
- CSV/XLSX upload and column normalization.
- Deterministic KPI calculations when source fields exist.
- Data-quality warnings and Markdown/CSV downloads.
- Optional Claude analysis of aggregate KPIs and findings; raw data rows are not sent to Claude.
- Meta API configuration-status panel.
- Unit tests for KPI calculations and missing-data behavior.

## Important limitations

- **Claude integration requires an Anthropic API key and API billing/credits.** A Claude.ai subscription alone does not automatically include API usage.
- **No live Meta API calls are implemented yet.**
- **No campaigns are created, published, paused, or modified.**
- AI output is advisory and must be reviewed by a human. Missing metrics are not invented.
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
python -m pytest -q
```

## Configuration

Set `ANTHROPIC_API_KEY` in your local environment or Streamlit Community Cloud → app Settings → Secrets. Optional: set `CLAUDE_MODEL`; the default is `claude-sonnet-5-5`.

Example Streamlit Secrets:

```toml
ANTHROPIC_API_KEY = "your-key-here"
CLAUDE_MODEL = "claude-sonnet-5-5"
```

Never commit the key or a `.env` file. The Meta variables are placeholders only until the read-only adapter is implemented.

## Architecture

- `app.py`: Streamlit dashboard and explicit Claude AI actions.
- `analytics.py`: normalization, quality checks, deterministic KPI calculations.
- `claude_client.py`: minimal Claude Messages API wrapper.
- `reporting.py`: Markdown report builder.
- `meta_client.py`: intentionally incomplete read-only Meta adapter scaffold.
- `tests/`: unit tests.

## Roadmap

1. Harden upload validation and broaden Meta export column mappings.
2. Implement Meta Marketing API read-only access with authorization and tests.
3. Improve structured Claude-assisted planning and evidence-grounded report narratives.
4. Add Google Ads only after Meta read-only integration and tests are stable.
5. Any future campaign write feature requires a review/approval workflow, budget caps, authorization, and audit logs.
