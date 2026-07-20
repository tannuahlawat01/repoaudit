"""
RepoAudit — Streamlit Web App
------------------------------
User pastes a GitHub repo URL, the app calls the ReAct agent
(agent/react_agent.py -> run_agent), and displays the final report.
"""

import streamlit as st
import traceback
import os

# ---------------------------------------------------------------------
# Make sure secrets set in Streamlit Cloud are available as env vars,
# since agent/react_agent.py reads GROQ_API_KEY via os.getenv() + dotenv.
# ---------------------------------------------------------------------
if "GROQ_API_KEY" in st.secrets:
    os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]

from agent.react_agent import run_agent

# ---------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="RepoAudit",
    page_icon="🔍",
    layout="wide",
)

st.title("🔍 RepoAudit")
st.caption("Paste a GitHub repository URL to get an automated audit report.")

# ---------------------------------------------------------------------
# UI - input
# ---------------------------------------------------------------------
repo_url = st.text_input(
    "GitHub Repository URL",
    placeholder="https://github.com/username/repo",
)

run_button = st.button("Run Audit", type="primary", disabled=not repo_url)

# ---------------------------------------------------------------------
# Run pipeline + display report
# ---------------------------------------------------------------------
if run_button:
    if not repo_url.strip():
        st.warning("Please enter a valid GitHub repository URL.")
        st.stop()

    with st.spinner("Running RepoAudit ReAct agent... this can take a moment."):
        try:
            result = run_agent(repo_url.strip())
        except Exception as e:
            st.error(f"Audit failed: {e}")
            with st.expander("Error details"):
                st.code(traceback.format_exc())
            st.stop()

    st.subheader("📋 Audit Report")
    st.markdown(result)

    st.download_button(
        "Download Report (Markdown)",
        data=result,
        file_name="repoaudit_report.md",
        mime="text/markdown",
    )

else:
    st.info("Enter a GitHub repo URL above and click **Run Audit** to begin.")
