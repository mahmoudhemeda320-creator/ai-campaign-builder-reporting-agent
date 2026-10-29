# Project Specification — AI Campaign Builder & Reporting Agent

## Purpose
Build a web dashboard for performance marketers to prepare campaign drafts, analyze advertising exports, and eventually connect to ad platforms through controlled, auditable integrations.

## Current scope
- Streamlit web dashboard.
- Campaign brief form for client, business model, objective, target market, destination URL, currency, budgets, dates, audience, offer, tracking status, and KPI target.
- Optional Claude-generated draft recommendations using the Anthropic Messages API.
- CSV/XLSX upload and known-column normalization.
- Deterministic KPI calculations only when required source fields are present.
- Data quality warnings, Markdown report download, normalized CSV download.
- Optional Claude analysis using aggregate KPIs and findings only; raw report rows are not sent to Claude.
- Meta API status panel that clearly indicates live retrieval is not implemented.
- Automated unit tests for KPI math, missing fields, zero denominators, and empty data.

## Current KPI definitions
- CTR (%) = selected clicks / impressions × 100. Link clicks are preferred when present; otherwise clicks are used.
- CPC = spend / selected clicks.
- CPM = spend / impressions × 1,000.
- CPA = spend / reported results.
- ROAS = reported conversion value / spend.
- Undefined ratios remain N/A when source data or a non-zero denominator is missing.
- These calculations are descriptive. They do not prove profitability or incrementality.

## Data quality requirements
- Never invent missing spend, results, conversion value, currency, or attribution settings.
- Flag missing common columns, blanks/non-numeric values, and negative values for review.
- Confirm reporting period, reporting level, account timezone, currency, attribution window, and meaning of Results before drawing business conclusions.
- Distinguish platform-attributed results from Shopify/CRM/store outcomes.
- Clearly separate measured facts, hypotheses, and recommendations in Claude output.

## Future integrations
1. Implement Meta Marketing API read-only access first.
2. Validate token and account access, use least-privilege permissions, handle pagination/rate limits/errors, and normalize API responses to the same internal schema.
3. Expand Claude-assisted structured campaign planning and evidence-grounded report narratives. Treat model output as suggestions, not executable commands.
4. Add Google Ads only after Meta read-only integration and tests are stable.

## Safety and approvals
- Default to read-only.
- This MVP must not create, publish, pause, delete, or modify live campaigns.
- Never commit credentials, tokens, .env, client exports, or personal data.
- Keep secrets in environment variables or a secret manager; redact them from logs and errors.
- Send campaign briefs to Claude only after explicit user selection. For report analysis, send aggregate metrics/findings, not raw rows.
- Any future write feature must require a preview and explicit human approval of the exact account, objective, destination, schedule, budget, and changes.
- Add spend caps, idempotency, authorization, audit logs, and fail-closed behavior before live writes.
- Do not expose an unauthenticated dashboard publicly.

## Acceptance criteria
- App starts with streamlit run app.py.
- CSV and Excel exports can be uploaded and previewed.
- KPI calculations only appear when source data supports them.
- Quality checks and downloadable reports are available.
- Claude features remain disabled without a configured API key and never publish live campaigns.
- No live API or campaign mutation happens.
- python -m pytest -q passes.

## Roadmap
- Phase 1: harden upload validation, broaden export mappings, improve tests.
- Phase 2: Meta read-only adapter, token/account validation, API tests, timestamps and metadata.
- Phase 3: structured campaign drafts and human review.
- Phase 4: authenticated, controlled publishing only after explicit approval and safeguards.
