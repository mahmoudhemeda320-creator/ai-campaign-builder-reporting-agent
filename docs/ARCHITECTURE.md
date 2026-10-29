# MVP Architecture

## Flow

1. User enters a campaign brief or uploads an ad report.
2. UI validates basic required fields.
3. Analytics layer normalizes known export headers and calculates only available metrics.
4. Quality checks flag missing columns and non-numeric values.
5. Report builder creates a deterministic Markdown report for export.
6. When explicitly requested, the Claude client sends the campaign brief or aggregate report summary to the Anthropic Messages API and displays the generated advice.
7. Meta adapter remains a disabled scaffold until official API behavior, permissions, and tests are implemented.

## Trust boundaries

- Uploaded data is treated as untrusted input.
- Claude is called only after an explicit user action.
- Campaign planning sends the brief fields; report analysis sends aggregate KPIs, quality checks, and findings rather than raw campaign rows.
- Model output is advisory and must never directly execute arbitrary actions.
- Application code validates all parameters.
- Live account actions require explicit user confirmation and a separate execution path.
- API keys and tokens must never be included in source code, prompts, reports, or logs.

## Next integration design

Use a platform adapter with separate read and write capabilities. First implement read-only Insights retrieval with account allowlisting, pagination, rate-limit handling, and normalized data schema. Do not implement write operations until read-only integration tests pass.
