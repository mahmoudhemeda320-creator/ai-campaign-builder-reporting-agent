from datetime import datetime, timezone
import pandas as pd

def build_markdown_report(filename: str, df: pd.DataFrame, kpis: dict, checks: list, findings: list) -> str:
    lines = [
        "# Campaign Performance Report",
        "",
        f"- **Source file:** {filename}",
        f"- **Generated (UTC):** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"- **Rows analyzed:** {len(df)}",
        "- **Status:** CSV/XLSX analysis only; no live campaign changes were made.",
        "",
        "## KPI Summary",
        "",
        "| Metric | Value |",
        "|---|---:|",
    ]
    if kpis:
        for key, value in kpis.items():
            shown = "N/A" if value is None or pd.isna(value) else f"{value:,.2f}"
            lines.append(f"| {key.replace('_', ' ').upper()} | {shown} |")
    else:
        lines.append("| No recognized metrics | N/A |")
    lines += ["", "## Data Quality", ""]
    for check in checks:
        lines.append(f"- **{check['level'].upper()}:** {check['message']}")
    lines += ["", "## Findings", ""]
    for finding in findings:
        lines.append(f"- {finding}")
    lines += [
        "",
        "## Limitations",
        "",
        "- Currency, account timezone, attribution window, and reporting level must be verified against the source export.",
        "- Platform-attributed conversions may differ from website, store, or CRM outcomes.",
        "- Profit and incremental lift are not calculated without the required data and methodology.",
        "- Missing source fields are not estimated or fabricated.",
        "",
    ]
    return "\\n".join(lines)
