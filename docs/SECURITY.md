# Security and Approval Rules

- Default to read-only.
- No live publishing, pausing, deleting, or budget changes in this MVP.
- Keep credentials in environment variables or a secret manager.
- Never commit `.env`, tokens, customer data, or account exports.
- Validate uploaded file types and sizes before processing in a hosted deployment.
- Add authentication and authorization before exposing the dashboard publicly.
- Add rate limits, CSRF/session protections appropriate to the deployment architecture.
- Enforce account allowlists and least-privilege API permissions.
- Require explicit approval of the exact account, campaign, budget, dates, objective, and destination before any future write operation.
- Implement spend caps, idempotency keys, audit events, and fail-closed behavior before live writes.
- Redact secrets from errors and logs.
