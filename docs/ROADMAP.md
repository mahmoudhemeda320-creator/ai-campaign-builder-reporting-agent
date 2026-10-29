# Implementation Roadmap

## Phase 1 — MVP
- [x] Campaign brief form
- [x] CSV/XLSX upload
- [x] Basic data normalization
- [x] KPI calculations with missing-data handling
- [x] Data-quality warnings
- [x] Markdown report and normalized CSV downloads
- [x] Claude API wrapper and explicit AI actions
- [ ] Broaden Meta export column mapping and add file-size limits
- [ ] Add unit tests for Claude prompt construction and error handling

## Phase 2 — Meta read-only
- [ ] Confirm Meta app, permissions, business verification/review requirements
- [ ] Implement token validation and account access check
- [ ] Implement Insights retrieval and pagination
- [ ] Normalize API responses into shared schema
- [ ] Add mocked API integration tests and rate-limit/error handling
- [ ] Display retrieval timestamp, timezone, currency, and source

## Phase 3 — Campaign draft creation
- [ ] Define platform-specific campaign schema
- [ ] Validate objectives, budgets, dates, targeting, destination, and conversion event
- [ ] Generate a reviewable preview
- [ ] Create paused/non-delivering objects only if supported
- [ ] Record object IDs and audit logs

## Phase 4 — Controlled publishing
- [ ] Add authentication and roles
- [ ] Add explicit approval UI
- [ ] Add budget caps and high-impact change confirmation
- [ ] Add idempotency and audit trails
- [ ] Add rollback guidance and production readiness checks
