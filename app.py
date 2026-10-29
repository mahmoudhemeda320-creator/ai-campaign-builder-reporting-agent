import os
from io import BytesIO
import pandas as pd
import streamlit as st
from analytics import normalize_columns, calculate_kpis, quality_checks, summarize_performance
from reporting import build_markdown_report
from meta_client import MetaReadOnlyClient, MetaConfigurationError

st.set_page_config(page_title="AI Campaign Builder & Reporting Agent", page_icon="📊", layout="wide")
st.title("AI Campaign Builder & Reporting Agent")
st.caption("MVP • Campaign planning + CSV/XLSX reporting • Live Meta Ads publishing is disabled")

with st.sidebar:
    st.header("Project status")
    st.info("MVP mode: no campaign is created, published, paused, or modified.")
    st.write("**Platform:** Meta Ads")
    st.write("**Data sources:** CSV / Excel")
    st.write("**Live Meta API:** read-only scaffold, not configured by default")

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
            "audience": audience, "offer": offer, "tracking": tracking, "kpi_target": kpi_target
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
            for item in summarize_performance(df, kpis):
                st.write(f"- {item}")
            report = build_markdown_report(uploaded.name, df, kpis, checks, summarize_performance(df, kpis))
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
st.caption("Security: keep tokens in environment variables or a secret manager. Never commit .env files or use live publishing until approval controls and tests are implemented.")
