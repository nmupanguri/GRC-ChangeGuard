"""
Control Overview - Display test results and control status
"""

import streamlit as st
import sys
import os
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../src'))

from changeguard.config import load_config
from changeguard.controls import CHANGE_001

st.set_page_config(page_title="Control Overview", layout="wide")
st.title("📊 Control Overview")

try:
    config = load_config()
    if not config.github_token:
        st.error("GitHub token not configured")
        st.stop()
except Exception as e:
    st.error(f"Configuration error: {e}")
    st.stop()

# Test Controls
st.markdown("### Run Tests")

col1, col2, col3 = st.columns(3)

with col1:
    test_target = st.selectbox(
        "Test Target",
        ["Configured Repository", "Custom Repository"],
        help="Choose where to run tests"
    )

owner = config.github_owner
repo = config.github_repository

if test_target == "Custom Repository":
    col_a, col_b = st.columns(2)
    with col_a:
        owner = st.text_input("Owner", value=config.github_owner or "")
    with col_b:
        repo = st.text_input("Repository", value=config.github_repository or "")

if st.button("🔄 Run All Controls", type="primary"):
    with st.spinner("Running control tests..."):
        try:
            result = CHANGE_001.test_with_fixture_data(token=config.github_token)

            # Display metrics
            st.markdown("### Results")
            metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)

            with metric_col1:
                st.metric(
                    "Status",
                    "✅ PASS" if result['status'] == 'pass' else "❌ FAIL",
                    help="Overall control status"
                )

            with metric_col2:
                st.metric(
                    "Records Tested",
                    result['records_tested'],
                    help="Number of PRs evaluated"
                )

            with metric_col3:
                st.metric(
                    "Exceptions Found",
                    result['exceptions_found'],
                    help="Number of violations detected"
                )

            with metric_col4:
                pass_rate = (
                    (result['records_tested'] - result['exceptions_found'])
                    / result['records_tested'] * 100
                    if result['records_tested'] > 0 else 0
                )
                st.metric(
                    "Pass Rate",
                    f"{pass_rate:.1f}%",
                    help="% of PRs without violations"
                )

            # Control Details
            st.markdown("### CHANGE-001: Segregation of Duties")
            with st.expander("Control Details", expanded=True):
                col_detail1, col_detail2 = st.columns(2)
                with col_detail1:
                    st.markdown("""
                    **Objective:**
                    Ensure that pull request reviewers and mergers are
                    different accounts, and authors cannot approve their
                    own changes.

                    **Violations Detected:**
                    """)
                    for i, finding in enumerate(result['findings'], 1):
                        st.markdown(f"- {i}. {finding['exception_type']}")

                with col_detail2:
                    st.markdown("""
                    **Test Coverage:**
                    """)
                    st.markdown(f"""
                    - PRs Evaluated: {result['records_tested']}
                    - Violations: {result['exceptions_found']}
                    - Execution Time: {result['execution_timestamp']}
                    """)

            # Findings Table
            if result['findings']:
                st.markdown("### Detailed Findings")
                findings_data = []
                for f in result['findings']:
                    findings_data.append({
                        "PR #": f['pr_number'],
                        "Title": f['pr_title'][:40],
                        "Type": f['exception_type'],
                        "Author": f['pr_author'],
                        "Merged By": f['merged_by']
                    })

                df = pd.DataFrame(findings_data)
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.success("✅ No violations detected")

        except Exception as e:
            st.error(f"Error running tests: {e}")
            import traceback
            with st.expander("Debug Info"):
                st.code(traceback.format_exc())

st.markdown("---")
st.markdown("**ℹ️** Use the sidebar to navigate to Findings and Evidence Explorer.")
