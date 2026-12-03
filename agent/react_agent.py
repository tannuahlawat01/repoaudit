"""
agent/react_agent.py

The core ReAct (Reason + Act) loop for RepoAudit.

Calls the full audit pipeline (tools/audit_pipeline.py) — consistency
checks, code quality, security scanning, test estimation, and scoring —
so the agent reasons over the complete picture, not just documentation
consistency.
"""

import os
import json
from groq import Groq
from dotenv import load_dotenv
from tools.audit_pipeline import run_full_audit

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

MAX_STEPS = 5  # safety limit — prevents infinite loops if the agent gets confused


def fetch_repo(repo_url: str) -> str:
    """
    Run the complete RepoAudit pipeline (fetch, structure, consistency,
    code quality, secrets, tests, scoring) and return a JSON summary
    for the agent to reason over.
    """

    result = run_full_audit(repo_url)

    # Don't send the entire file_tree to the LLM — too large and mostly
    # irrelevant to the agent's reasoning at this stage
    summary = {
        "repo_url": repo_url,
        "language": result["factsheet"].language,
        "frameworks": result["factsheet"].frameworks,
        "has_dockerfile": result["factsheet"].has_dockerfile,
        "has_ci": result["factsheet"].has_ci,
        "has_tests": result["factsheet"].has_tests,
        "overall_score": result["score"]["overall_score"],
        "category_scores": result["score"]["category_scores"],
        "total_findings": len(result["findings"]),
        "top_findings": [
            {
                "rule_id": f.rule_id,
                "category": f.category,
                "priority": f.priority.value,
                "message": f.message,
            }
            for f in result["findings"][:10]
        ],
    }

    return json.dumps(summary, indent=2)


# Tool registry: maps a tool name the LLM can call to the actual Python function
TOOLS = {
    "fetch_repo": fetch_repo,
}

TOOL_DESCRIPTIONS = """
Available tools:
- fetch_repo(repo_url: str) -> runs a complete audit of the repository:
  fetches it, detects its stack (language/frameworks/Docker/CI/tests),
  checks documentation-code consistency, code quality, security issues,
  and test coverage, then returns an overall score (0-100), a per-category
  score breakdown, and the top findings.
"""

SYSTEM_PROMPT = f"""You are RepoAudit, an autonomous agent that audits GitHub
repositories for documentation-code consistency and quality.

{TOOL_DESCRIPTIONS}

You must reason step by step using this exact format:

Thought: <your reasoning about what to do next>
Action: <tool_name>
Action Input: <input to the tool>

After you receive an Observation, continue with more Thought/Action steps,
or if you have enough information, respond with:

Thought: <final reasoning>
Final Answer: <a clear summary of the repo's overall score, its strongest
and weakest categories, and the 2-3 most important fixes to prioritize>

Only call one tool at a time. Always start with a Thought.
"""


def run_agent(repo_url: str) -> str:
    """Runs the ReAct loop for a single repo URL and returns the final answer."""

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Audit this repository: {repo_url}"},
    ]

    for step in range(MAX_STEPS):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
        )
        reply = response.choices[0].message.content
        print(f"\n--- Step {step + 1} ---\n{reply}")

        messages.append({"role": "assistant", "content": reply})

        if "Final Answer:" in reply:
            return reply.split("Final Answer:")[-1].strip()

        if "Action:" in reply and "Action Input:" in reply:
            tool_name = reply.split("Action:")[1].split("\n")[0].strip()
            tool_input = reply.split("Action Input:")[1].split("\n")[0].strip()

            if tool_name in TOOLS:
                observation = TOOLS[tool_name](tool_input)
            else:
                observation = f"Error: unknown tool '{tool_name}'"

            messages.append({"role": "user", "content": f"Observation: {observation}"})
        else:
            # Agent didn't follow the format — stop rather than loop forever
            return "Agent did not produce a valid Action or Final Answer."

    return "Max steps reached without a final answer."


if __name__ == "__main__":
    result = run_agent("https://github.com/psf/requests")

    print("\n=== FINAL RESULT ===")
    print(result)