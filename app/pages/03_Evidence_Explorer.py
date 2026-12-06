"""
Evidence Explorer - Explore control test evidence and PR data
"""

import streamlit as st
import sys
import os
import pandas as pd
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../src'))

from changeguard.config import load_config
from changeguard.fixtures import fetch_fixture_prs, enrich_pr_with_documented_data

st.set_page_config(page_title="Evidence Explorer", layout="wide")
st.title("🔍 Evidence Explorer")
st.markdown("Explore pull request data and control testing evidence.")

try:
    config = load_config()
    if not config.github_token:
        st.error("GitHub token not configured")
        st.stop()
except Exception as e:
    st.error(f"Configuration error: {e}")
    st.stop()

# Load PR data
with st.spinner("Loading evidence..."):
    try:
        prs = fetch_fixture_prs(token=config.github_token)
        prs = [enrich_pr_with_documented_data(pr, token=config.github_token) for pr in prs]
    except Exception as e:
        st.error(f"Error loading evidence: {e}")
        st.stop()

st.markdown(f"### Pull Request Data ({len(prs)} records)")

# Summary
col1, col2, col3, col4 = st.columns(4)
with col1:
    merged_count = sum(1 for pr in prs if pr.get("merged_at"))
    st.metric("Merged PRs", merged_count)
with col2:
    closed_count = sum(1 for pr in prs if not pr.get("merged_at"))
    st.metric("Closed/Unmerged", closed_count)
with col3:
    total_reviews = sum(len(pr.get("documented_reviews", [])) for pr in prs)
    st.metric("Documented Reviews", total_reviews)
with col4:
    documented_mergers = sum(1 for pr in prs if pr.get("documented_merger"))
    st.metric("Documented Mergers", documented_mergers)

# View options
st.markdown("### Display Options")
col_view1, col_view2 = st.columns(2)
with col_view1:
    view_mode = st.radio("View Mode", ["Table", "Details"], horizontal=True)
with col_view2:
    sort_by = st.selectbox("Sort By", ["PR Number", "Title", "State"])

# Sort PRs
if sort_by == "PR Number":
    prs_sorted = sorted(prs, key=lambda x: x.get("number", 0), reverse=True)
elif sort_by == "Title":
    prs_sorted = sorted(prs, key=lambda x: x.get("title", ""))
else:
    prs_sorted = sorted(prs, key=lambda x: x.get("merged_at") is None)

# Display evidence
if view_mode == "Table":
    st.markdown("### Pull Requests")
    table_data = []
    for pr in prs_sorted:
        is_merged = pr.get("merged_at") is not None
        doc_reviews = pr.get("documented_reviews", [])
        doc_merger = pr.get("documented_merger")

        table_data.append({
            "PR #": pr.get("number"),
            "Title": pr.get("title", "")[:40],
            "Author": pr.get("user", {}).get("login", "unknown"),
            "Status": "🔗 Merged" if is_merged else "❌ Closed",
            "Reviews": len(doc_reviews),
            "Merger": doc_merger.get("merger") if doc_merger else "—",
        })

    df = pd.DataFrame(table_data)
    st.dataframe(df, use_container_width=True, hide_index=True)

else:  # Details view
    st.markdown("### Pull Request Details")
    for pr in prs_sorted:
        with st.expander(f"PR #{pr['number']}: {pr['title'][:50]}"):
            col_detail1, col_detail2 = st.columns(2)

            with col_detail1:
                st.markdown("**PR Information:**")
                st.markdown(f"- **Number:** #{pr['number']}")
                st.markdown(f"- **Title:** {pr['title']}")
                st.markdown(f"- **State:** {pr.get('state')}")
                st.markdown(f"- **Author:** {pr.get('user', {}).get('login')}")
                st.markdown(f"- **URL:** [{pr['html_url'].split('/')[-1]}]({pr['html_url']})")

            with col_detail2:
                st.markdown("**Merge Information:**")
                st.markdown(f"- **Merged At:** {pr.get('merged_at') or 'Not merged'}")
                st.markdown(f"- **Merge Commit:** `{pr.get('merge_commit_sha', 'N/A')[:8]}`")
                api_merger = pr.get("merged_by", {}).get("login") if pr.get("merged_by") else "—"
                st.markdown(f"- **API Merged By:** {api_merger}")

            st.markdown("---")
            st.markdown("**Review Evidence:**")

            # Documented reviews
            doc_reviews = pr.get("documented_reviews", [])
            if doc_reviews:
                st.markdown("*Documented Reviews:*")
                for rev in doc_reviews:
                    state_icon = "✅" if rev['state'] == "APPROVED" else "⚠️"
                    st.markdown(
                        f"- {state_icon} **{rev['reviewer']}**: {rev['state']} (from {rev['source']})"
                    )
            else:
                st.markdown("*No documented reviews found*")

            # Documented merger
            doc_merger = pr.get("documented_merger")
            if doc_merger:
                st.markdown(f"*Documented Merger:* **{doc_merger['merger']}** (from {doc_merger['source']})")
            else:
                st.markdown("*No documented merger found*")

            # PR Body preview
            st.markdown("---")
            with st.expander("PR Body Preview"):
                body = pr.get("body", "(no body)")
                st.markdown(body[:500])

# Export evidence
st.markdown("---")
st.markdown("### Export Evidence")

col_export1, col_export2 = st.columns(2)

with col_export1:
    csv_data = pd.DataFrame([{
        "PR #": pr.get("number"),
        "Title": pr.get("title"),
        "Author": pr.get("user", {}).get("login"),
        "State": pr.get("state"),
        "Merged At": pr.get("merged_at"),
        "API Merged By": pr.get("merged_by", {}).get("login") if pr.get("merged_by") else "—",
        "Documented Merger": pr.get("documented_merger", {}).get("merger") if pr.get("documented_merger") else "—",
        "Review Count": len(pr.get("documented_reviews", [])),
    } for pr in prs]).to_csv(index=False)

    st.download_button(
        label="📥 Download Evidence as CSV",
        data=csv_data,
        file_name="changeguard_evidence.csv",
        mime="text/csv"
    )

with col_export2:
    json_data = json.dumps([{
        "number": pr.get("number"),
        "title": pr.get("title"),
        "author": pr.get("user", {}).get("login"),
        "documented_reviews": pr.get("documented_reviews", []),
        "documented_merger": pr.get("documented_merger"),
    } for pr in prs], indent=2)

    st.download_button(
        label="📥 Download Evidence as JSON",
        data=json_data,
        file_name="changeguard_evidence.json",
        mime="application/json"
    )
