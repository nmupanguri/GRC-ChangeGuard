"""
Findings - Display and explore control exceptions
"""

import streamlit as st
import sys
import os
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../src'))

from changeguard.config import load_config
from changeguard.controls import CHANGE_001

st.set_page_config(page_title="Findings", layout="wide")
st.title("🔴 Findings")
st.markdown("Control exceptions and violations detected in pull requests.")

try:
    config = load_config()
    if not config.github_token:
        st.error("GitHub token not configured")
        st.stop()
except Exception as e:
    st.error(f"Configuration error: {e}")
    st.stop()

# Run test to get findings
with st.spinner("Loading findings..."):
    try:
        result = CHANGE_001.test_with_fixture_data(token=config.github_token)
    except Exception as e:
        st.error(f"Error: {e}")
        st.stop()

# Display summary
findings = result['findings']
if not findings:
    st.success("✅ No findings - all controls passed!")
    st.stop()

# Summary metrics
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Findings", len(findings))
with col2:
    exception_types = {}
    for f in findings:
        exc_type = f['exception_type']
        exception_types[exc_type] = exception_types.get(exc_type, 0) + 1
    st.metric("Exception Types", len(exception_types))
with col3:
    st.metric("Records Tested", result['records_tested'])

# Filter options
st.markdown("### Filters")
col_filter1, col_filter2 = st.columns(2)

with col_filter1:
    exception_filter = st.multiselect(
        "Exception Type",
        sorted(set(f['exception_type'] for f in findings)),
        default=sorted(set(f['exception_type'] for f in findings))
    )

with col_filter2:
    author_filter = st.multiselect(
        "Author",
        sorted(set(f['pr_author'] for f in findings)),
        default=sorted(set(f['pr_author'] for f in findings))
    )

# Apply filters
filtered_findings = [
    f for f in findings
    if f['exception_type'] in exception_filter and f['pr_author'] in author_filter
]

# Display findings
st.markdown(f"### Results ({len(filtered_findings)} findings)")

for i, finding in enumerate(filtered_findings, 1):
    with st.expander(
        f"**#{i}** PR {finding['pr_number']}: {finding['pr_title']}",
        expanded=(i == 1)
    ):
        col_left, col_right = st.columns(2)

        with col_left:
            st.markdown(f"**Exception Type:** `{finding['exception_type']}`")
            st.markdown(f"**Description:** {finding['exception_description']}")
            st.markdown(f"**Author:** {finding['pr_author']}")
            st.markdown(f"**Merged By:** {finding['merged_by']}")

        with col_right:
            st.markdown(f"**PR Number:** #{finding['pr_number']}")
            st.markdown(f"**Merged At:** {finding['merged_at']}")
            st.markdown(f"**Detected At:** {finding['detected_at']}")
            st.markdown(f"**[View on GitHub →]({finding['pr_url']})")

        # Exception details
        st.markdown("---")
        st.markdown("**Control Violation Details:**")

        if finding['exception_type'] == 'same_reviewer_and_merger':
            st.markdown(f"""
            The same account performed both the review approval and the merge:
            - **Account:** {finding['merged_by']}
            - **Action 1:** Approved the pull request
            - **Action 2:** Merged the pull request

            **Why This Matters:**
            Segregation of duties requires that different people review and merge changes.
            When the same person performs both actions, there is insufficient review oversight.
            """)

        elif finding['exception_type'] == 'author_approved_own_pr':
            st.markdown(f"""
            The author of the change also approved their own pull request:
            - **Account:** {finding['pr_author']}
            - **Action 1:** Authored the pull request
            - **Action 2:** Approved the pull request

            **Why This Matters:**
            Authors should not approve their own changes. This violates the principle of
            independent review and can allow unauthorized or incorrect changes.
            """)

        elif finding['exception_type'] == 'no_approval':
            st.markdown(f"""
            The pull request was merged without any approval reviews:
            - **PR Number:** #{finding['pr_number']}
            - **Reviews:** 0 approvals
            - **Merged By:** {finding['merged_by']}

            **Why This Matters:**
            All changes should be reviewed and approved before merging. Merging without
            review bypasses the control and can introduce errors or security issues.
            """)

# Export findings
st.markdown("---")
st.markdown("### Export")
csv = pd.DataFrame(findings).to_csv(index=False)
st.download_button(
    label="📥 Download Findings as CSV",
    data=csv,
    file_name="changeguard_findings.csv",
    mime="text/csv"
)
