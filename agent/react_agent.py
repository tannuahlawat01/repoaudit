"""
agent/react_agent.py

The core ReAct (Reason + Act) loop for RepoAudit.

This skeleton uses ONE mock tool so we can prove the reasoning loop works
correctly before wiring in real tools (repo fetching, code analysis, etc.)
on Day 6. The loop logic itself will not change later — only the tool
registry gets populated with real functions.
"""

import os
import json
from groq import Groq
from dotenv import load_dotenv
from tools.repo_fetcher import build_repo_snapshot
from tools.structure_analyzer import build_factsheet
from dataclasses import asdict
from tools.consistency_checker import run_consistency_checks

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "llama-3.3-70b-versatile"

MAX_STEPS = 5  # safety limit — prevents infinite loops if the agent gets confused


# ---- Mock tool (temporary, replaced with real tools on Day 6) ----

def fetch_repo(repo_url: str) -> str:
    """
    Fetch a GitHub repository, build its FactSheet,
    run consistency checks, and return everything as JSON.
    """

    # Fetch repository
    snapshot = build_repo_snapshot(repo_url)

    # Build FactSheet
    factsheet = build_factsheet(
        repo_url,
        snapshot["files"]
    )

    # Run the consistency checker
    findings = run_consistency_checks(factsheet)

    # Convert FactSheet to dictionary
    facts = asdict(factsheet)

    # Don't send the entire repository contents to the LLM
    facts.pop("file_tree", None)

    # Add consistency checker findings
    facts["findings"] = [
        {
            "rule_id": finding.rule_id,
            "category": finding.category,
            "message": finding.message,
            "suggestion": finding.suggestion,
            "priority": finding.priority.value,# <-- change this only
            "estimated_fix_minutes": finding.estimated_fix_minutes,
        }
        for finding in findings
    ]

    # Return JSON
    return json.dumps(facts, indent=2)

# Tool registry: maps a tool name the LLM can call to the actual Python function
TOOLS = {
    "fetch_repo": fetch_repo,
}

TOOL_DESCRIPTIONS = """
Available tools:
- fetch_repo(repo_url: str) -> returns a JSON fact sheet describing the
  repository's language, frameworks, and presence of Docker/CI/tests.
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
Final Answer: <your conclusion>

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