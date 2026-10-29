"""Deterministic CSV/XLSX normalization and KPI calculations for the MVP."""
import math
import pandas as pd

ALIASES = {
    "spend": ["spend", "amount spent", "cost", "ad spend", "المبلغ المصروف", "الإنفاق"],
    "impressions": ["impressions", "impr.", "ظهور", "مرات الظهور"],
    "clicks": ["clicks (all)", "clicks", "all clicks", "النقرات"],
    "link_clicks": ["link clicks", "outbound clicks", "link_clicks", "نقرات الرابط"],
    "results": ["results", "purchases", "leads", "conversions", "website purchases", "النتائج", "عمليات الشراء"],
    "conversion_value": ["purchase conversion value", "conversion value", "website purchase conversion value", "revenue", "value", "قيمة التحويل"],
    "campaign_name": ["campaign name", "campaign", "اسم الحملة"],
    "date": ["reporting starts", "date", "day", "report date", "التاريخ"],
}

def _clean(s):
    return " ".join(str(s).strip().lower().replace("_", " ").split())

def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        raise ValueError("The uploaded file has no data rows.")
    out = df.copy()
    mapping = {}
    normalized = {_clean(c): c for c in out.columns}
    for canonical, aliases in ALIASES.items():
        for alias in aliases:
            key = _clean(alias)
            if key in normalized:
                mapping[normalized[key]] = canonical
                break
    out = out.rename(columns=mapping)
    for col in ["spend", "impressions", "clicks", "link_clicks", "results", "conversion_value"]:
        if col in out.columns:
            out[col] = pd.to_numeric(
                out[col].astype(str).str.replace(",", "", regex=False).str.replace("$", "", regex=False).str.strip(),
                errors="coerce"
            )
    return out

def _sum_if_present(df, key):
    if key not in df.columns:
        return None
    return float(df[key].sum(min_count=1)) if df[key].notna().any() else None

def _safe_div(a, b, multiplier=1.0):
    if a is None or b is None or b == 0 or pd.isna(a) or pd.isna(b):
        return None
    return float(a / b * multiplier)

def calculate_kpis(df: pd.DataFrame) -> dict:
    """Calculate aggregate metrics only when source columns exist."""
    totals = {key: _sum_if_present(df, key) for key in
              ["spend", "impressions", "clicks", "link_clicks", "results", "conversion_value"]}
    result = {k: v for k, v in totals.items() if v is not None}
    clicks_for_ctr = totals["link_clicks"] if totals["link_clicks"] is not None else totals["clicks"]
    if totals["impressions"] is not None and clicks_for_ctr is not None:
        result["ctr_pct"] = _safe_div(clicks_for_ctr, totals["impressions"], 100)
    if totals["spend"] is not None and clicks_for_ctr is not None:
        result["cpc"] = _safe_div(totals["spend"], clicks_for_ctr)
    if totals["spend"] is not None and totals["impressions"] is not None:
        result["cpm"] = _safe_div(totals["spend"], totals["impressions"], 1000)
    if totals["spend"] is not None and totals["results"] is not None:
        result["cpa"] = _safe_div(totals["spend"], totals["results"])
    if totals["spend"] is not None and totals["conversion_value"] is not None:
        result["roas"] = _safe_div(totals["conversion_value"], totals["spend"])
    return result

def quality_checks(df: pd.DataFrame) -> list:
    checks = []
    if df.empty:
        return [{"level": "warning", "message": "No data rows were found."}]
    checks.append({"level": "ok", "message": f"Loaded {len(df):,} rows and {len(df.columns):,} columns."})
    expected = ["spend", "impressions", "clicks", "results"]
    missing = [x for x in expected if x not in df.columns]
    if missing:
        checks.append({"level": "warning", "message": "Missing common reporting columns: " + ", ".join(missing) + ". Metrics requiring them will be N/A."})
    for col in ["spend", "impressions", "clicks", "link_clicks", "results", "conversion_value"]:
        if col in df.columns:
            invalid = int(df[col].isna().sum())
            if invalid:
                checks.append({"level": "warning", "message": f"{col}: {invalid} blank or non-numeric values were found."})
            if (df[col].dropna() < 0).any():
                checks.append({"level": "warning", "message": f"{col}: negative values found; verify adjustments or data quality."})
    if "campaign_name" in df.columns:
        checks.append({"level": "ok", "message": "Campaign name column detected; campaign-level breakdown can be added."})
    return checks

def summarize_performance(df: pd.DataFrame, kpis: dict) -> list:
    findings = []
    if "spend" in kpis:
        findings.append(f"Total spend in the uploaded rows: {kpis['spend']:,.2f} (currency inferred from the source file; not detected automatically).")
    if "ctr_pct" in kpis:
        basis = "link/outbound clicks" if "link_clicks" in df.columns else "clicks"
        findings.append(f"CTR calculated from {basis} divided by impressions: {kpis['ctr_pct']:.2f}%.")
    if "cpa" in kpis:
        findings.append(f"Cost per reported result: {kpis['cpa']:,.2f}; the source export's Results definition must be verified.")
    if "roas" in kpis:
        findings.append(f"ROAS: {kpis['roas']:.2f}x based on conversion value / spend; attribution and currency consistency are not independently verified.")
    if not findings:
        findings.append("Insufficient recognized numeric columns to calculate standard KPIs. Review the export headers.")
    findings.append("These are descriptive calculations, not proof of incrementality or profit.")
    return findings
