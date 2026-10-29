import os
import json
import pandas as pd
import streamlit as st
from analytics import normalize_columns, calculate_kpis, quality_checks, summarize_performance
from reporting import build_markdown_report
from meta_client import MetaReadOnlyClient, MetaConfigurationError
from claude_client import generate_claude_text, ClaudeConfigurationError


def get_claude_api_key():
    try:
        return st.secrets.get("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
    except Exception:
        return os.getenv("ANTHROPIC_API_KEY")

st.set_page_config(page_title="AI Campaign Builder & Reporting Agent", page_icon="📊", layout="wide")
st.title("AI Campaign Builder & Reporting Agent")
st.caption("MVP • Campaign planning + CSV/XLSX reporting • Live Meta Ads publishing is disabled")

with st.sidebar:
    st.header("Project status")
    st.info("MVP mode: no campaign is created, published, paused, or modified.")
    st.write("**Platform:** Meta Ads")
    st.write("**Data sources:** CSV / Excel")
    st.write("**Live Meta API:** read-only scaffold, not configured by default")
    if get_claude_api_key():
        st.success("**Claude AI:** API key configured")
    else:
        st.warning("**Claude AI:** add ANTHROPIC_API_KEY in Streamlit Secrets to enable AI features")

tab_plan, tab_report, tab_connection = st.tabs(["Campaign Planner", "Performance Report", "Meta API Status"])

with tab_plan:
    st.subheader("Campaign brief")
    with st.form("campaign_brief"):
        c1, c2 = st.columns(2)
        with c1:
            brand = st.text_input("Brand / client", placeholder="Brand name")
            business_model = st.selectbox("Business model", ["E-commerce", "Lead generation", "Awareness", "App", "Other"])
            objective = st.selectbox("Campaign objective", ["Sales", "Leads", "Traffic", "Awareness", "Engagement", "App promotion"])
            country = st.text_input("Target market", placeholder="e.g. Saudi Arabia")
            destination = st.text_input("Destination URL", placeholder="https://...")
        with c2:
            currency = st.selectbox("Currency", ["EGP", "SAR", "USD", "LYD", "KWD", "AED", "Other"])
            daily_budget = st.number_input("Daily budget", min_value=0.0, value=0.0, step=50.0)
            total_budget = st.number_input("Total budget (optional)", min_value=0.0, value=0.0, step=500.0)
            start_date = st.date_input("Start date")
            end_date = st.date_input("End date")
        audience = st.text_area("Audience / exclusions", placeholder="Location, age range if relevant, exclusions...")
        offer = st.text_area("Offer and key message", placeholder="Offer, product/service, differentiators...")
        tracking = st.selectbox("Tracking status", ["Unknown", "Confirmed", "Needs verification"])
        kpi_target = st.text_input("Primary KPI target (optional)", placeholder="e.g. CPA ≤ 80 SAR or ROAS ≥ 4")
        use_claude_plan = st.checkbox("Generate detailed campaign recommendations with Claude (API usage may incur cost)")
        submitted = st.form_submit_button("Validate brief and create plan", type="primary")

    if submitted:
        missing = []
        for field, value in [("Brand / client", brand), ("Target market", country), ("Offer", offer), ("Audience", audience)]:
            if not value.strip():
                missing.append(field)
        if not destination.strip():
            missing.append("Destination URL")
        if daily_budget <= 0:
            missing.append("Daily budget greater than zero")
        if end_date < start_date:
            missing.append("End date must be on or after start date")
        st.session_state["brief"] = {
            "brand": brand, "business_model": business_model, "objective": objective,
            "country": country, "destination": destination, "currency": currency,
            "daily_budget": daily_budget, "total_budget": total_budget,
            "start_date": str(start_date), "end_date": str(end_date),
            "audience": audience, "offer": offer, "tracking": tracking, "kpi_target": kpi_target,
            "use_claude_plan": use_claude_plan
        }
        if missing:
            st.warning("The brief is incomplete. Resolve these items before launch readiness:")
            for item in missing:
                st.write(f"- {item}")
        else:
            st.success("Brief validation passed for the fields checked. This is a planning preview only.")
        st.markdown("### Initial campaign structure (draft)")
        st.write(f"- **Client:** {brand or 'Not specified'}")
        st.write(f"- **Platform:** Meta Ads")
        st.write(f"- **Objective:** {objective}")
        st.write(f"- **Business model:** {business_model}")
        st.write(f"- **Market:** {country or 'Not specified'}")
        st.write(f"- **Budget:** {daily_budget:,.2f} {currency}/day" if daily_budget else "- **Budget:** Not specified")
        st.write(f"- **Dates:** {start_date} → {end_date}")
        st.write("- **Structure proposal:** 1 campaign → prospecting ad set(s) + retargeting only if sufficient audience volume and tracking are confirmed → multiple creative variations.")
        st.write("- **Pre-launch checks:** verify Pixel/CAPI events, domain/URL, offer claims, creative approvals, account timezone, and conversion attribution.")
        st.write("- **Status:** Draft only. No Meta API write request was made.")
        if destination and not destination.lower().startswith(("https://", "http://")):
            st.warning("Destination URL should include http:// or https://.")
        if tracking != "Confirmed":
            st.warning("Tracking is not confirmed. Verify Pixel/CAPI and the selected conversion event before optimizing for conversions.")
        if use_claude_plan:
            if missing:
                st.info("Complete the required brief fields before requesting a Claude-generated plan.")
            else:
                with st.spinner("Claude is preparing campaign recommendations..."):
                    try:
                        brief_for_claude = dict(st.session_state["brief"])
                        brief_for_claude.pop("use_claude_plan", None)
                        ai_plan = generate_claude_text(
                            prompt=json.dumps(brief_for_claude, ensure_ascii=False, indent=2),
                            system_prompt=(
                                "You are a senior performance media buyer specializing in Meta Ads. "
                                "Write in clear practical Arabic unless the brief clearly asks for another language. "
                                "Create a structured draft: objective and funnel, campaign/ad-set structure, budget allocation only within the supplied budget, creative test plan, tracking checks, KPIs, risks, and first 7-day decision rules. "
                                "Do not invent benchmarks or missing facts. Mark assumptions explicitly. This is advice only; never claim a campaign was created or published."
                            ),
                            api_key=get_claude_api_key(),
                        )
                        st.markdown("### Claude AI — campaign plan draft")
                        st.markdown(ai_plan)
                    except ClaudeConfigurationError as exc:
                        st.error(str(exc))

with tab_report:
    st.subheader("Upload Meta Ads export")
    uploaded = st.file_uploader("Choose CSV or Excel file", type=["csv", "xlsx", "xls"])
    if uploaded:
        try:
            if uploaded.name.lower().endswith(".csv"):
                raw = pd.read_csv(uploaded)
            else:
                raw = pd.read_excel(uploaded)
            df = normalize_columns(raw)
            st.write("Preview of normalized data")
            st.dataframe(df.head(20), use_container_width=True)
            checks = quality_checks(df)
            st.markdown("### Data quality")
            for check in checks:
                (st.success if check["level"] == "ok" else st.warning)(check["message"])
            kpis = calculate_kpis(df)
            st.markdown("### KPI summary")
            preferred = ["spend", "impressions", "clicks", "link_clicks", "results", "conversion_value", "ctr_pct", "cpc", "cpm", "cpa", "roas"]
            available = [x for x in preferred if x in kpis]
            cols = st.columns(min(5, max(1, len(available))))
            for i, key in enumerate(available):
                cols[i % len(cols)].metric(key.replace("_", " ").upper(), f"{kpis[key]:,.2f}" if pd.notna(kpis[key]) else "N/A")
            st.markdown("### Findings")
            findings = summarize_performance(df, kpis)
            for item in findings:
                st.write(f"- {item}")
            if st.button("Analyze performance with Claude AI", key="claude_report_analysis"):
                safe_summary = {
                    "source_file": uploaded.name,
                    "rows_analyzed": int(len(df)),
                    "aggregate_kpis": {key: (None if pd.isna(value) else float(value)) for key, value in kpis.items()},
                    "data_quality_checks": checks,
                    "deterministic_findings": findings,
                }
                with st.spinner("Claude is analyzing the aggregate KPIs and findings..."):
                    try:
                        ai_report = generate_claude_text(
                            prompt=json.dumps(safe_summary, ensure_ascii=False, indent=2, default=str),
                            api_key=get_claude_api_key(),
                            system_prompt=(
                                "You are a rigorous senior performance marketing analyst. Write in practical Egyptian Arabic. "
                                "Analyze only the aggregate KPI values, data quality checks, and findings supplied. "
                                "Do not infer unavailable metrics or claim causality from correlations. Separate facts, hypotheses, and recommendations. "
                                "Discuss spend/results/CPA/ROAS/CTR/CPC/CPM/CVR only where supplied, identify data gaps, prioritize next actions, and state what evidence is needed. "
                                "The raw campaign rows are not provided; do not pretend you inspected them."
                            ),
                        )
                        st.markdown("### Claude AI — performance analysis")
                        st.markdown(ai_report)
                        st.download_button(
                            "Download Claude AI analysis", ai_report,
                            file_name="claude-campaign-analysis.md", mime="text/markdown"
                        )
                    except ClaudeConfigurationError as exc:
                        st.error(str(exc))
            report = build_markdown_report(uploaded.name, df, kpis, checks, findings)
            st.download_button("Download Markdown report", report, file_name="campaign-performance-report.md", mime="text/markdown")
            st.download_button("Download normalized CSV", df.to_csv(index=False).encode("utf-8-sig"), file_name="normalized-campaign-data.csv", mime="text/csv")
        except Exception as exc:
            st.error(f"Could not process this file: {exc}")
            st.caption("Check the file format and column headers. The original file is not sent to an external service by this MVP.")

with tab_connection:
    st.subheader("Meta Marketing API — connection status")
    st.write("The starter project does not connect to an ad account unless environment variables are deliberately configured.")
    try:
        client = MetaReadOnlyClient.from_env()
        status = client.configuration_status()
        if status["configured"]:
            st.success("Credentials are present. This MVP still does not execute API calls automatically.")
            st.json({k: v for k, v in status.items() if k != "configured"})
            st.warning("Before enabling read-only retrieval, implement token validation, account authorization, and least-privilege checks. No write methods exist in this starter.")
        else:
            st.info(status["message"])
    except MetaConfigurationError as exc:
        st.warning(str(exc))

st.divider()
st.caption("Security: keep ANTHROPIC_API_KEY and platform tokens in Streamlit Secrets or environment variables. Claude receives the campaign brief only when AI planning is selected; report analysis sends aggregate KPIs and findings, not raw rows. Never commit secrets or enable live publishing without approval controls and tests.")
