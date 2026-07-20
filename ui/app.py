"""
ui/app.py

Modern Streamlit frontend for RepoAudit
"""

import time
import requests
import streamlit as st
import plotly.graph_objects as go

API_BASE_URL = "http://127.0.0.1:8000"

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

/* Force the sidebar to always stay visible and full-width, regardless
   of whatever collapsed/expanded state Streamlit or the browser tries
   to apply. The collapse button itself stays visible and clickable
   (harmless, since it can no longer actually collapse anything) —
   this avoids ever getting locked out with no way to re-expand it. */
section[data-testid="stSidebar"]{
    background:#0C1622;
    border-right:1px solid #203040;
    min-width:320px !important;
    width:320px !important;
    transform:none !important;
    visibility:visible !important;
}

/* Hide Streamlit menu/footer */

#MainMenu{visibility:hidden;}
footer{visibility:hidden;}
header{visibility:hidden;}

/* Hero */

.hero{
    background:linear-gradient(
        135deg,
        rgba(79,209,197,.12),
        rgba(95,168,255,.05)
    );

    border:1px solid rgba(255,255,255,.06);

    border-radius:22px;

    padding:40px;

    margin-bottom:30px;
}

.hero h1{

    font-family:'Space Grotesk';

    font-size:54px;

    margin-bottom:10px;

}

.hero p{

    color:#9DB0C4;

    font-size:18px;

    line-height:1.7;

    max-width:700px;

}

/* Cards */

.card{

background:#101B28;

border-radius:18px;

padding:24px;

border:1px solid #203040;

margin-bottom:18px;

transition:.25s;

}

.card:hover{

transform:translateY(-4px);

border-color:#4FD1C5;

}

.metric-title{

color:#8CA3B8;

font-size:14px;

letter-spacing:.5px;

text-transform:uppercase;

}

.metric-value{

font-size:34px;

font-weight:700;

font-family:'Space Grotesk';

}

/* Streamlit metric */

div[data-testid="stMetric"]{

background:#101B28;

border-radius:16px;

padding:16px;

border:1px solid #223244;

}

/* Buttons */

.stButton>button{

width:100%;

height:48px;

border:none;

border-radius:14px;

background:linear-gradient(90deg,#4FD1C5,#5FA8FF);

color:white;

font-weight:600;

transition:.25s;

}

.stButton>button:hover{

transform:translateY(-2px);

box-shadow:0 10px 25px rgba(79,209,197,.25);

}

/* Findings */

.critical{

border-left:5px solid #FF5A5F;

padding-left:12px;

}

.high{

border-left:5px solid #FF914D;

padding-left:12px;

}

.medium{

border-left:5px solid #F4B942;

padding-left:12px;

}

.low{

border-left:5px solid #3DDC97;

padding-left:12px;

}

/* AI Box */

.ai-box{

background:#111C29;

border-left:5px solid #4FD1C5;

padding:24px;

border-radius:16px;

line-height:1.8;

}

/* Empty state */

.empty{

padding:40px;

text-align:center;

border:1px dashed #304050;

border-radius:18px;

color:#AAB7C7;

}

/* Code */

code{

color:#5FA8FF;

}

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

    run_audit = st.button(
        "🔍 Analyze Repository",
        type="primary",
        use_container_width=True,
    )

    run_agent_audit = st.button(
        "🧠 AI Summary",
        use_container_width=True,
    )

    run_readme = st.button(
        "📝 Generate README",
        use_container_width=True,
    )

    st.divider()

    st.markdown("### 🚀 Popular Repositories")

    st.code("facebook/react")
    st.code("vercel/next.js")
    st.code("microsoft/vscode")
    st.code("langchain-ai/langchain")

    st.divider()

    st.caption(
        "Average runtime\n\n"
        "• Audit : ~60 sec\n"
        "• AI Summary : +20 sec\n"
        "• README : +15 sec"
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

# ---------------------- Quick Overview ----------------------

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

# Shared thresholds — used consistently by BOTH charts so red/yellow/green
# means the same thing everywhere on the page, not just per-chart.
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
            number={
                "suffix": "/100",
                "font": {
                    "size": 44,
                    "color": "white",
                },
            },
            gauge={
                "axis": {
                    "range": [0, 100],
                    "tickcolor": "#94A3B8",
                },
                "bar": {
                    "color": color,
                    "thickness": 0.35,
                },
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
        paper_bgcolor="#071018",
        plot_bgcolor="#071018",
        font=dict(color="white"),
        height=300,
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

            x=values,

            y=categories,

            orientation="h",

            marker=dict(color=colors),

            text=[f"{i}/100" for i in values],

            textposition="outside",

        )

    )

    fig.update_layout(

        paper_bgcolor="#071018",

        plot_bgcolor="#071018",

        font=dict(color="white"),

        xaxis=dict(range=[0, 100]),

        height=340,

        margin=dict(l=20, r=20, t=20, b=20),

    )

    return fig


# ---------------------------------------------------------
# Main Result Renderer
# ---------------------------------------------------------

def render_audit_results(data):

    st.success("✅ Repository analysis completed.")

    # ---------------- Repository Overview ----------------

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

    # ---------------- Charts ----------------

    left, right = st.columns([1, 2])

    with left:

        st.plotly_chart(

            score_gauge(data["overall_score"]),

            use_container_width=True,

        )

    with right:

        st.plotly_chart(

            category_bar_chart(data["category_scores"]),

            use_container_width=True,

        )

    st.divider()

    # ---------------- Tabs ----------------

    findings_tab, report_tab, badges_tab = st.tabs(

        [

            "🚨 Findings",

            "📄 Report",

            "🏷️ Badges",

        ]

    )

    # =======================================================
    # Findings
    # =======================================================

    with findings_tab:

        priority_order = {

            "Critical": 0,

            "High": 1,

            "Medium": 2,

            "Low": 3,

        }

        icons = {

            "Critical": "🔴",

            "High": "🟠",

            "Medium": "🟡",

            "Low": "🟢",

        }

        priorities = sorted(

            list(set(f["priority"] for f in data["findings"])),

            key=lambda x: priority_order[x],

        )

        selected = st.multiselect(

            "Priority Filter",

            priorities,

            default=priorities,

        )

        findings = [

            f

            for f in data["findings"]

            if f["priority"] in selected

        ]

        findings = sorted(

            findings,

            key=lambda x: priority_order[x["priority"]],

        )

        st.caption(

            f"Showing {len(findings)} findings"

        )

        for item in findings:

            css = item["priority"].lower()

            with st.expander(

                f"{icons[item['priority']]}  {item['rule_id']}"

            ):

                st.markdown(

                    f"<div class='{css}'>",

                    unsafe_allow_html=True,

                )

                st.write(

                    f"**Category:** {item['category']}"

                )

                st.write(

                    f"**Issue:** {item['message']}"

                )

                st.write(

                    f"**Suggestion:** {item['suggestion']}"

                )

                st.write(

                    f"**Estimated Fix:** {item['estimated_fix_minutes']} minutes"

                )

                st.markdown(

                    "</div>",

                    unsafe_allow_html=True,

                )

    # =======================================================
    # Report
    # =======================================================

    with report_tab:

        st.markdown("### 📑 AI Generated Audit Report")

        st.markdown(data["report_markdown"])

        st.download_button(

            "⬇ Download Markdown Report",

            data=data["report_markdown"],

            file_name="RepoAudit_Report.md",

            mime="text/markdown",

        )

    # =======================================================
    # Badges
    # =======================================================

    with badges_tab:

        st.markdown("### README Badges")

        st.code(

            data["badges"],

            language="markdown",

        )

        st.caption(

            "Copy these badges directly into your GitHub README."

        )

# ---------------------------------------------------------
# Actions
# ---------------------------------------------------------

def analysis_progress(message):
    """Renders a paced progress animation. Returns the progress bar
    object so the CALLER can .empty() it only once the real backend
    request has actually finished — otherwise the bar completes
    instantly while the real 60-90s wait still happens with nothing
    on screen, which is misleading."""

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
        time.sleep(0.4)  # paces the animation instead of flashing instantly

    return progress


# ===========================
# Run Audit
# ===========================

if run_audit:

    if not repo_url:

        st.warning("Please enter a GitHub repository URL.")

    else:

        progress_bar = analysis_progress("🤖 Finalizing AI audit...")

        try:

            response = requests.post(
                f"{API_BASE_URL}/audit",
                json={"repo_url": repo_url},
                timeout=180,
            )

            response.raise_for_status()

            progress_bar.empty()

            render_audit_results(response.json())

        except requests.exceptions.ConnectionError:

            progress_bar.empty()

            st.error(
                "Could not connect to the FastAPI server.\n\nRun:\n\nuvicorn api.main:app --reload"
            )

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

            response = requests.post(
                f"{API_BASE_URL}/audit/agent",
                json={"repo_url": repo_url},
                timeout=240,
            )

            response.raise_for_status()

            progress_bar.empty()

            summary = response.json()["summary"]

            st.markdown("## 🧠 AI Repository Review")

            st.markdown(
                f"""
<div class="ai-box">

{summary}

</div>
""",
                unsafe_allow_html=True,
            )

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

            response = requests.post(
                f"{API_BASE_URL}/audit/readme",
                json={"repo_url": repo_url},
                timeout=180,
            )

            response.raise_for_status()

            progress_bar.empty()

            readme = response.json()["readme_markdown"]

            st.markdown("## 📝 AI Generated README")

            col1, col2 = st.columns([4,1])

            with col1:
                st.markdown(readme)

            with col2:

                st.download_button(
                    "⬇ Download",
                    readme,
                    file_name="README.md",
                    mime="text/markdown",
                    use_container_width=True,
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

GitHub API • FastAPI • Groq (LLaMA 3.3) • Plotly • Streamlit

</div>
""",
unsafe_allow_html=True,
)