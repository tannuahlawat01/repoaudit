# RepoAudit

**Autonomous GitHub Portfolio Auditor Agent** — a single-agent ReAct system that audits repositories for documentation-code consistency, code quality, security, and test coverage, and generates a fact-grounded README rewrite.

![Language](https://img.shields.io/badge/Language-Python-blue)
![Framework](https://img.shields.io/badge/Backend-FastAPI-009688)
![UI](https://img.shields.io/badge/UI-Streamlit-FF4B4B)
![LLM](https://img.shields.io/badge/LLM-Groq%20(LLaMA%203.3)-orange)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---
**Live demo:** [repoaudit.streamlit.app](https://repoaudit-9deorgiamsmcpa9wdyu7sj.streamlit.app/)
---
## Overview

Most portfolio repositories don't fail because the code is weak — they fail because the repository doesn't communicate the work. A missing installation section, a Dockerfile no one mentions, a FastAPI backend with no note about its own Swagger docs. Recruiters spend under a minute per repo; these gaps cost real opportunities.

RepoAudit is a ReAct-based agent that reasons across a repository's artifacts rather than checking them in isolation. It doesn't just ask "does a README exist" — it asks "does the README accurately represent what's actually in this repo," cross-referencing documentation against real code, config, and CI/CD signals.

## What it does

- **Fetches** any public GitHub repository via the GitHub REST API
- **Detects** the tech stack: language, frameworks, Docker, CI/CD, test presence
- **Checks consistency** between documentation and code using a rule-based engine (e.g. *"Dockerfile exists but README has no Docker section"*, *"FastAPI detected but no mention of the auto-generated `/docs` endpoint"*)
- **Analyzes code quality**: cyclomatic complexity and maintainability (`radon`), dead code (`vulture`)
- **Scans for secrets**: known-pattern regex plus Shannon-entropy detection for unlabeled high-randomness strings, with context-aware filtering to reduce false positives
- **Estimates test coverage** as a proxy metric (test-to-source file ratio, config presence, assertion quality) — deliberately not real coverage, since a static auditor should never execute arbitrary code from a repo it didn't write
- **Scores** the repository 0–100 across 7 weighted categories, using a transparent, fully explainable formula — no black-box LLM rating
- **Generates a fact-grounded README rewrite**, strictly separating deterministic fact extraction from the one constrained LLM call, to eliminate hallucinated features or tech stack claims
- **Reasons autonomously** via a ReAct (Reason + Act) loop: the agent decides what to check next based on what it's already found, then synthesizes a prioritized, human-readable summary

## Architecture

```
User (repo URL)
      │
      ▼
RepoFetcher ──► StructureAnalyzer + DependencyParser
      │                        │
      ▼                        ▼
                  FactSheet (shared contract)
                        │
                        ▼
              ReAct Agent Loop
        (Thought → Action → Observation)
                        │
        ┌───────┬───────┼───────┬────────┐
        ▼       ▼       ▼       ▼        ▼
ConsistencyChecker  CodeAnalyzer  SecretScanner  TestEstimator
        │       │       │        │
        └───────┴───────┴────────┘
                        │
                        ▼
                 ScoringEngine
                        │
        ┌───────────────┼────────────────┐
        ▼                                 ▼
  ReportGenerator                  READMEGenerator
        │                                 │
        └────────────────┬────────────────┘
                          ▼
              FastAPI backend (REST API)
                          │
                          ▼
                Streamlit frontend (UI)
```

Single-agent ReAct was chosen deliberately over a multi-agent framework (LangGraph, CrewAI) — the reasoning here is tool *selection* and cross-referencing, not multi-persona negotiation, so a hand-rolled loop keeps the architecture explainable without unnecessary complexity.

## Tech stack

| Layer | Technology | Why |
|---|---|---|
| Agent reasoning | Groq API (LLaMA 3.3 70B), hand-rolled ReAct loop | Fast inference, no framework overhead for a single-agent design |
| Backend | FastAPI | Async-friendly, auto-generates Swagger docs at `/docs` |
| Frontend | Streamlit + Plotly | Rapid UI development, interactive gauge/bar charts |
| Static analysis | `radon`, `vulture`, `bandit` | Mature, validated tools — the agent's value is in reasoning over their output, not reimplementing complexity metrics |
| Repository access | GitHub REST API | Read-only file tree, contents, and metadata (stars/forks/license) |
| Storage | Local JSON / in-memory | No persistence layer needed for a single-audit MVP |

## Project structure

```
repoaudit/
├── shared_schema.py          # FactSheet, Finding, Priority — the shared data contract
├── agent/
│   └── react_agent.py        # ReAct loop, tool registry, LLM reasoning
├── tools/
│   ├── repo_fetcher.py        # GitHub API — file tree, contents, repo metadata
│   ├── structure_analyzer.py  # Language, framework, Docker/CI/test detection
│   ├── dependency_parser.py   # requirements.txt / package.json parsing
│   ├── consistency_checker.py # 25+ documentation-code consistency rules
│   ├── code_analyzer.py       # Complexity, maintainability, dead code
│   ├── secret_scanner.py      # Regex + entropy-based secret detection
│   ├── test_estimator.py      # Test coverage proxy metrics
│   ├── scoring_engine.py      # Weighted 7-category scoring formula
│   ├── badge_generator.py     # shields.io badge generation
│   ├── report_generator.py    # Markdown audit report generation
│   ├── readme_generator.py    # Fact-grounded README rewrite
│   └── audit_pipeline.py      # Orchestrates the full end-to-end audit
├── api/
│   └── main.py                # FastAPI backend — REST endpoints
├── ui/
│   └── app.py                 # Streamlit frontend
└── tests/
    ├── test_pipeline.py       # Integration test against a real repo
    └── sample_repos.json
```

## Installation

**Requirements:** Python 3.10+, a [GitHub personal access token](https://github.com/settings/tokens) (public_repo scope), a [Groq API key](https://console.groq.com).

```bash
git clone https://github.com/tannuahlawat01/repoaudit.git
cd repoaudit
python -m venv venv
venv\Scripts\activate      # Windows
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
GITHUB_TOKEN=your_github_token_here
GROQ_API_KEY=your_groq_key_here
```

## Usage

RepoAudit is a two-service application — run both in separate terminals.

**Terminal 1 — start the API backend:**
```bash
uvicorn api.main:app --reload
```
Swagger docs available at `http://127.0.0.1:8000/docs`.

**Terminal 2 — start the UI:**
```bash
streamlit run ui/app.py
```
Opens at `http://localhost:8501`. Paste a public GitHub repository URL and choose an action:
- **Analyze Repository** — full audit with score, category breakdown, and findings
- **AI Summary** — the same audit, plus an agent-synthesized natural language verdict
- **Generate README** — a fact-grounded README rewrite for the analyzed repository

## Scoring methodology

Each of the 7 categories (Documentation, Portfolio Readiness, Code Quality, Recruiter Impression, Architecture, Security, Testing) starts at 100 and is penalized per finding by priority (Critical −40, High −20, Medium −10, Low −5), capped at the 6 worst findings per category so a mature codebase with many minor issues isn't scored identically to one with a few severe ones. A critical security finding caps the entire Security category at 30/100 regardless of other passing checks. The overall score is a weighted sum across all 7 categories. The full formula lives in `tools/scoring_engine.py` — every number is explainable, not an opaque LLM rating.

## Known limitations

- **Test coverage is a proxy metric**, not real code coverage — a static auditor should never execute untrusted code from an arbitrary repository
- **Entropy-based secret detection** has a documented false-positive tendency on legitimately high-randomness non-secret strings (multipart boundaries, hashes, nonces); context-aware filtering reduces but does not eliminate this
- **Full audits take 60–90+ seconds** (live GitHub API calls plus static analysis on every source file), which is a known constraint on free-tier deployment platforms with shorter request timeouts

## Future work

- Autonomous pull request generation (open a PR with the suggested README/badge fixes directly, rather than requiring manual copy-paste)
- Historical score tracking across commits
- Repository-to-repository portfolio ranking

## Contributors

- **[Tannu Ahlawat](https://github.com/tannuahlawat01)** — Agent core (ReAct loop), consistency rules engine, code quality analysis, secret scanning, test estimation, scoring engine, README generator, FastAPI backend, Streamlit UI
- **Payal Pandey** — Repository fetching, structure analysis, dependency parsing, badge generation, report generation

## License

MIT