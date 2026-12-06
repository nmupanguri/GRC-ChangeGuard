"""
ChangeGuard Dashboard - Main Entry Point

Display GitHub change-management control test results and findings.
"""

import streamlit as st
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

from changeguard.config import load_config
from changeguard.controls import CHANGE_001

st.set_page_config(
    page_title="ChangeGuard",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .success-box {
        background-color: #d1e7dd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #198754;
    }
    .error-box {
        background-color: #f8d7da;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #dc3545;
    }
</style>
""", unsafe_allow_html=True)

st.title("🔍 ChangeGuard")
st.markdown("**Automated GitHub Change-Management Control Testing**")

# Load configuration
try:
    config = load_config()
    if not config.github_token:
        st.warning("⚠️ GitHub token not configured in `.env` file.")
        st.info("Configure `.env` with GITHUB_TOKEN to test repositories.")
        st.stop()
except Exception as e:
    st.error(f"Configuration error: {e}")
    st.stop()

# Main layout
col_main, col_sidebar = st.columns([3, 1])

with col_main:
    st.markdown("""
    ChangeGuard automates testing of GitHub change-management controls to identify
    potential segregation-of-duties violations and other compliance exceptions.

    **Current Implementation:**
    - **CHANGE-001**: Segregation of Duties in Pull Request Reviews
    """)

    # Test Interface
    st.markdown("### 🧪 Test Repository")
    with st.form("test_form"):
        col1, col2 = st.columns(2)
        with col1:
            owner = st.text_input(
                "Repository Owner",
                value=config.github_owner or "nmupanguri",
                help="GitHub account or organization"
            )
        with col2:
            repo = st.text_input(
                "Repository Name",
                value=config.github_repository or "changeguard-test-fixtures",
                help="Repository name"
            )

        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            submitted = st.form_submit_button("🔄 Run Tests", type="primary", use_container_width=True)
        with col_btn2:
            st.form_submit_button("📋 Load Example", use_container_width=True)

        if submitted and (owner and repo):
            with st.spinner(f"Testing {owner}/{repo}..."):
                try:
                    result = CHANGE_001.test_with_fixture_data(token=config.github_token)

                    # Results Summary
                    st.markdown("### 📊 Test Results")

                    # Metrics
                    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
                    with metric_col1:
                        status_text = "✅ PASS" if result['status'] == 'pass' else "❌ FAIL"
                        st.metric("Status", status_text)
                    with metric_col2:
                        st.metric("Records Tested", result['records_tested'])
                    with metric_col3:
                        st.metric("Exceptions Found", result['exceptions_found'])
                    with metric_col4:
                        if result['records_tested'] > 0:
                            pass_rate = (
                                (result['records_tested'] - result['exceptions_found'])
                                / result['records_tested'] * 100
                            )
                        else:
                            pass_rate = 0
                        st.metric("Pass Rate", f"{pass_rate:.0f}%")

                    # Findings
                    if result['findings']:
                        st.markdown(f"### 🔴 Violations Detected ({len(result['findings'])})")
                        for finding in result['findings']:
                            with st.expander(
                                f"PR #{finding['pr_number']}: {finding['pr_title'][:50]}"
                            ):
                                col_f1, col_f2 = st.columns(2)
                                with col_f1:
                                    st.markdown(f"**Type:** `{finding['exception_type']}`")
                                    st.markdown(f"**Description:** {finding['exception_description']}")
                                with col_f2:
                                    st.markdown(f"**Author:** {finding['pr_author']}")
                                    st.markdown(f"**Merged By:** {finding['merged_by']}")
                                st.markdown(f"[View PR on GitHub →]({finding['pr_url']})")
                    else:
                        st.success("✅ No violations detected - all tests passed!")

                    # Next steps
                    st.markdown("---")
                    st.info("""
                    **Next Steps:**
                    - 📊 View detailed results in **Control Overview**
                    - 🔴 Explore violations in **Findings**
                    - 🔍 Examine PR evidence in **Evidence Explorer**
                    """)

                except Exception as e:
                    st.error(f"Error running tests: {e}")
                    with st.expander("Debug Information"):
                        st.code(str(e))

with col_sidebar:
    st.markdown("### 📚 Documentation")
    st.markdown("""
    **Quick Links:**
    - [Control Overview](/Control_Overview)
    - [Findings](/Findings)
    - [Evidence Explorer](/Evidence_Explorer)

    **What is CHANGE-001?**

    Segregation of Duties control that validates:
    - Approver ≠ Merger
    - Author ≠ Approver
    - Every merge requires approval
    """)

st.markdown("---")
st.markdown("""
<div style="text-align: center; color: gray; font-size: 0.9rem;">
    ChangeGuard • GitHub Change-Management Control Testing<br>
    <a href="https://github.com/nmupanguri/changeguard-test-fixtures" target="_blank">Test Fixtures</a> |
    <a href="#" target="_blank">Documentation</a>
</div>
""", unsafe_allow_html=True)

