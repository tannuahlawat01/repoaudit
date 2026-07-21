"""
app.py

Modern Streamlit frontend for RepoAudit — wired DIRECTLY to the Python
pipeline (no separate FastAPI server needed, so this deploys as a single
Streamlit Cloud app).

Calls the same functions api/main.py calls:
  - tools.audit_pipeline.run_full_audit
  - tools.readme_generator.generate_full_readme
  - agent.react_agent.run_agent
"""

import os
import time
import streamlit as st
import plotly.graph_objects as go

# ---------------------------------------------------------------------
# Secrets -> env vars (agent/react_agent.py reads GROQ_API_KEY via os.getenv)
# ---------------------------------------------------------------------
if "GROQ_API_KEY" in st.secrets:
    os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
if "GITHUB_TOKEN" in st.secrets:
    os.environ["GITHUB_TOKEN"] = st.secrets["GITHUB_TOKEN"]

from tools.audit_pipeline import run_full_audit
from tools.readme_generator import generate_full_readme
from agent.react_agent import run_agent

st.set_page_config(
    page_title="RepoAudit AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------- CSS ----------------------

st.markdown(
    """
<style>

@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap');

html,body,[data-testid="stAppViewContainer"]{
    background:#071018;
    color:#F3F4F6;
    font-family:'IBM Plex Sans',sans-serif;
}

[data-testid="stHeader"]{
    background:transparent;
}

section[data-testid="stSidebar"]{
    background:#0C1622;
    border-right:1px solid #203040;
    min-width:320px !important;
    width:320px !important;
    transform:none !important;
    visibility:visible !important;
}

#MainMenu{visibility:hidden;}
footer{visibility:hidden;}
header{visibility:hidden;}

.hero{
    background:linear-gradient(135deg, rgba(79,209,197,.12), rgba(95,168,255,.05));
    border:1px solid rgba(255,255,255,.06);
    border-radius:22px;
    padding:40px;
    margin-bottom:30px;
}
.hero h1{ font-family:'Space Grotesk'; font-size:54px; margin-bottom:10px; }
.hero p{ color:#9DB0C4; font-size:18px; line-height:1.7; max-width:700px; }

.card{
    background:#101B28; border-radius:18px; padding:24px;
    border:1px solid #203040; margin-bottom:18px; transition:.25s;
}
.card:hover{ transform:translateY(-4px); border-color:#4FD1C5; }

.metric-title{ color:#8CA3B8; font-size:14px; letter-spacing:.5px; text-transform:uppercase; }
.metric-value{ font-size:34px; font-weight:700; font-family:'Space Grotesk'; }

div[data-testid="stMetric"]{
    background:#101B28; border-radius:16px; padding:16px; border:1px solid #223244;
}

.stButton>button{
    width:100%; height:48px; border:none; border-radius:14px;
    background:linear-gradient(90deg,#4FD1C5,#5FA8FF);
    color:white; font-weight:600; transition:.25s;
}
.stButton>button:hover{ transform:translateY(-2px); box-shadow:0 10px 25px rgba(79,209,197,.25); }

.critical{ border-left:5px solid #FF5A5F; padding-left:12px; }
.high{ border-left:5px solid #FF914D; padding-left:12px; }
.medium{ border-left:5px solid #F4B942; padding-left:12px; }
.low{ border-left:5px solid #3DDC97; padding-left:12px; }

.ai-box{
    background:#111C29; border-left:5px solid #4FD1C5;
    padding:24px; border-radius:16px; line-height:1.8;
}

.empty{
    padding:40px; text-align:center; border:1px dashed #304050;
    border-radius:18px; color:#AAB7C7;
}

code{ color:#5FA8FF; }

</style>
""",
    unsafe_allow_html=True,
)

# ---------------------- Sidebar ----------------------

with st.sidebar:
    st.markdown("## 🤖 RepoAudit AI")
    st.caption("Autonomous GitHub Repository Intelligence")
    st.divider()

    repo_url = st.text_input(
        "Repository URL",
        placeholder="https://github.com/owner/repo",
    )

    run_audit = st.button("🔍 Analyze Repository", type="primary", use_container_width=True)
    run_agent_audit = st.button("🧠 AI Summary", use_container_width=True)
    run_readme = st.button("📝 Generate README", use_container_width=True)

    st.divider()
    st.markdown("### 🚀 Popular Repositories")
    st.code("facebook/react")
    st.code("vercel/next.js")
    st.code("microsoft/vscode")
    st.code("langchain-ai/langchain")

    st.divider()
    st.caption(
        "Average runtime\n\n"
        "• Audit : ~30-60 sec\n"
        "• AI Summary : +30-60 sec\n"
        "• README : +30 sec"
    )

# ---------------------- Hero ----------------------

st.markdown(
    """
<div class="hero">
<h1>Repository Intelligence</h1>
<p>
Analyze documentation, security, architecture, test coverage and
overall repository quality using an AI-powered multi-stage audit.
Paste any public GitHub repository and let RepoAudit inspect it like
an experienced code reviewer.
</p>
</div>
""",
    unsafe_allow_html=True,
)

# ---------------------- Quick Overview placeholders ----------------------

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("📘 Documentation", "--")
with col2:
    st.metric("🔒 Security", "--")
with col3:
    st.metric("🧪 Testing", "--")
with col4:
    st.metric("⭐ Overall Health", "--")

# ---------------------------------------------------------
# Charts
# ---------------------------------------------------------

SCORE_LOW_THRESHOLD = 50
SCORE_HIGH_THRESHOLD = 80


def score_color(value: float) -> str:
    if value >= SCORE_HIGH_THRESHOLD:
        return "#3DDC97"
    elif value >= SCORE_LOW_THRESHOLD:
        return "#F4B942"
    return "#FF6B6B"


def score_gauge(score: float):
    color = score_color(score)
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "/100", "font": {"size": 44, "color": "white"}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#94A3B8"},
                "bar": {"color": color, "thickness": 0.35},
                "bgcolor": "#152231",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, SCORE_LOW_THRESHOLD], "color": "#2C1B22"},
                    {"range": [SCORE_LOW_THRESHOLD, SCORE_HIGH_THRESHOLD], "color": "#2C2A18"},
                    {"range": [SCORE_HIGH_THRESHOLD, 100], "color": "#183127"},
                ],
            },
        )
    )
    fig.update_layout(
        paper_bgcolor="#071018", plot_bgcolor="#071018",
        font=dict(color="white"), height=300,
        margin=dict(l=10, r=10, t=10, b=10),
    )
    return fig


def category_bar_chart(scores):
    categories = list(scores.keys())
    values = list(scores.values())
    colors = [score_color(s) for s in values]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=values, y=categories, orientation="h",
            marker=dict(color=colors),
            text=[f"{i}/100" for i in values],
            textposition="outside",
        )
    )
    fig.update_layout(
        paper_bgcolor="#071018", plot_bgcolor="#071018",
        font=dict(color="white"), xaxis=dict(range=[0, 100]),
        height=340, margin=dict(l=20, r=20, t=20, b=20),
    )
    return fig


# ---------------------------------------------------------
# Direct pipeline calls (replacing FastAPI HTTP calls)
# ---------------------------------------------------------

def call_audit(repo_url: str) -> dict:
    """Runs run_full_audit() directly and reshapes it into the dict
    render_audit_results() expects (same shape api/main.py used to return)."""
    result = run_full_audit(repo_url)

    return {
        "language": result["factsheet"].language,
        "frameworks": result["factsheet"].frameworks,
        "stars": result["metadata"]["stars"],
        "forks": result["metadata"]["forks"],
        "license": result["metadata"]["license"],
        "description": result["metadata"]["description"],
        "overall_score": result["score"]["overall_score"],
        "category_scores": result["score"]["category_scores"],
        "findings": [
            {
                "rule_id": f.rule_id,
                "category": f.category,
                "message": f.message,
                "suggestion": f.suggestion,
                "priority": f.priority.value,
                "estimated_fix_minutes": f.estimated_fix_minutes,
            }
            for f in result["findings"]
        ],
        "badges": result["badges"],
        "report_markdown": result["report"],
        "_raw": result,  # keep raw result around in case readme gen needs it
    }


def call_readme(repo_url: str) -> str:
    result = run_full_audit(repo_url)
    return generate_full_readme(
        repo_url=repo_url,
        fs=result["factsheet"],
        findings=result["findings"],
        overall_score=result["score"]["overall_score"],
    )


def call_agent_summary(repo_url: str) -> str:
    return run_agent(repo_url)


# ---------------------------------------------------------
# Main Result Renderer
# ---------------------------------------------------------

def render_audit_results(data):
    st.success("✅ Repository analysis completed.")

    st.markdown("## 📦 Repository Overview")
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.metric("Language", data["language"])
    with c2:
        st.metric("⭐ Stars", f"{data['stars']:,}")
    with c3:
        st.metric("🍴 Forks", f"{data['forks']:,}")
    with c4:
        st.metric("📜 License", data["license"])
    with c5:
        st.metric("Overall Score", f"{data['overall_score']}/100")

    if data["description"]:
        st.caption(data["description"])

    st.divider()

    left, right = st.columns([1, 2])
    with left:
        st.plotly_chart(score_gauge(data["overall_score"]), use_container_width=True)
    with right:
        st.plotly_chart(category_bar_chart(data["category_scores"]), use_container_width=True)

    st.divider()

    findings_tab, report_tab, badges_tab = st.tabs(["🚨 Findings", "📄 Report", "🏷️ Badges"])

    with findings_tab:
        priority_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
        icons = {"Critical": "🔴", "High": "🟠", "Medium": "🟡", "Low": "🟢"}

        priorities = sorted(
            list(set(f["priority"] for f in data["findings"])),
            key=lambda x: priority_order[x],
        )
        selected = st.multiselect("Priority Filter", priorities, default=priorities)

        findings = [f for f in data["findings"] if f["priority"] in selected]
        findings = sorted(findings, key=lambda x: priority_order[x["priority"]])

        st.caption(f"Showing {len(findings)} findings")

        for item in findings:
            css = item["priority"].lower()
            with st.expander(f"{icons[item['priority']]}  {item['rule_id']}"):
                st.markdown(f"<div class='{css}'>", unsafe_allow_html=True)
                st.write(f"**Category:** {item['category']}")
                st.write(f"**Issue:** {item['message']}")
                st.write(f"**Suggestion:** {item['suggestion']}")
                st.write(f"**Estimated Fix:** {item['estimated_fix_minutes']} minutes")
                st.markdown("</div>", unsafe_allow_html=True)

    with report_tab:
        st.markdown("### 📑 AI Generated Audit Report")
        st.markdown(data["report_markdown"])
        st.download_button(
            "⬇ Download Markdown Report",
            data=data["report_markdown"],
            file_name="RepoAudit_Report.md",
            mime="text/markdown",
        )

    with badges_tab:
        st.markdown("### README Badges")
        st.code(data["badges"], language="markdown")
        st.caption("Copy these badges directly into your GitHub README.")


# ---------------------------------------------------------
# Actions
# ---------------------------------------------------------

def analysis_progress(message):
    progress = st.progress(0)
    steps = [
        "📥 Cloning repository...",
        "📂 Parsing project structure...",
        "📘 Checking documentation...",
        "🔒 Running security analysis...",
        "🧪 Detecting tests...",
        "📊 Computing repository score...",
        message,
    ]
    for i, step in enumerate(steps):
        progress.progress((i + 1) / len(steps), text=step)
        time.sleep(0.4)
    return progress


# ===========================
# Run Audit
# ===========================

if run_audit:
    if not repo_url:
        st.warning("Please enter a GitHub repository URL.")
    else:
        progress_bar = analysis_progress("🤖 Finalizing audit...")
        try:
            data = call_audit(repo_url)
            progress_bar.empty()
            render_audit_results(data)
        except Exception as e:
            progress_bar.empty()
            st.error(str(e))

# ===========================
# AI Summary
# ===========================

if run_agent_audit:
    if not repo_url:
        st.warning("Please enter a repository URL.")
    else:
        progress_bar = analysis_progress("🧠 Groq (LLaMA 3.3) is reasoning...")
        try:
            summary = call_agent_summary(repo_url)
            progress_bar.empty()
            st.markdown("## 🧠 AI Repository Review")
            st.markdown(f"""<div class="ai-box">\n\n{summary}\n\n</div>""", unsafe_allow_html=True)
        except Exception as e:
            progress_bar.empty()
            st.error(str(e))

# ===========================
# README Generator
# ===========================

if run_readme:
    if not repo_url:
        st.warning("Please enter a repository URL.")
    else:
        progress_bar = analysis_progress("📝 Generating README...")
        try:
            readme = call_readme(repo_url)
            progress_bar.empty()
            st.markdown("## 📝 AI Generated README")
            col1, col2 = st.columns([4, 1])
            with col1:
                st.markdown(readme)
            with col2:
                st.download_button(
                    "⬇ Download", readme, file_name="README.md",
                    mime="text/markdown", use_container_width=True,
                )
        except Exception as e:
            progress_bar.empty()
            st.error(str(e))

# ===========================
# Empty State
# ===========================

if not (run_audit or run_agent_audit or run_readme):
    st.markdown(
        """
<div class="empty">
<h2>🚀 Ready to Analyze</h2>
Paste any public GitHub repository into the sidebar and choose an action.
Examples:

facebook/react
microsoft/vscode
vercel/next.js
langchain-ai/langchain
</div>
""",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------
# Footer
# ---------------------------------------------------------

st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown(
    """
<div style='text-align:center;color:#94A3B8;font-size:14px;'>
Built with ❤️ using
GitHub API • Groq (LLaMA 3.3) • Plotly • Streamlit
</div>
""",
    unsafe_allow_html=True,
)
