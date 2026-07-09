# RepoAudit 🤖

**An autonomous AI-powered GitHub repository auditing agent that evaluates repository quality, structure, documentation, and development readiness.**

RepoAudit helps developers and teams quickly understand the health of a software repository by automatically analyzing source code, dependencies, project structure, and engineering practices. It generates a structured repository profile that can be further evaluated by an AI agent to provide actionable insights.

---

## 🚀 Why RepoAudit?

Understanding an unfamiliar codebase can be time-consuming. Developers, recruiters, and open-source contributors often need to manually inspect:

* Project structure
* Programming languages and frameworks
* Dependencies
* Documentation quality
* Testing setup
* CI/CD practices
* Development readiness

RepoAudit automates this initial analysis and provides a quick overview of repository health.

---

# ✨ Features

### 📂 Repository Analysis

* Fetches GitHub repository metadata and files
* Builds a structured repository snapshot
* Analyzes project organization

### 🔍 Codebase Understanding

* Detects programming languages
* Identifies frameworks and technologies
* Generates repository insights

### 📦 Dependency Analysis

* Extracts dependencies from:

  * `requirements.txt`
  * `package.json`

* Cleans dependency information for analysis

### ⚙️ Engineering Practice Checks

Detects the presence of:

* Docker configuration
* CI/CD workflows
* Test directories
* README documentation

### 🤖 AI Agent Integration

* Uses an autonomous agent workflow
* Enables intelligent repository auditing and recommendations

---

# 🏗️ Architecture Overview

```
                 GitHub Repository
                        |
                        ▼
              Repository Fetcher
                        |
                        ▼
              Repository Snapshot
                        |
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
Structure Analyzer  Dependency Parser  Documentation Analyzer
        |
        ▼
              Repository FactSheet
                        |
                        ▼
                 AI Audit Agent
                        |
                        ▼
          Quality Report & Recommendations
```

---

# 📁 Project Structure

```
RepoAudit/
│
├── agent/
│   └── ReAct agent implementation
│
├── api/
│   └── API layer
│
├── tools/
│   ├── repo_fetcher.py
│   ├── structure_analyzer.py
│   └── dependency_parser.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

# 📋 Repository FactSheet

RepoAudit generates a structured representation containing:

| Field           | Description                       |
| --------------- | --------------------------------- |
| Repository URL  | Source repository location        |
| Language        | Primary programming language      |
| Frameworks      | Detected frameworks               |
| Docker Support  | Docker configuration availability |
| CI/CD           | Continuous integration setup      |
| Tests           | Test infrastructure availability  |
| README Sections | Documentation coverage            |
| Dependencies    | External libraries used           |
| File Tree       | Repository structure              |

---

# 🛠️ Tech Stack

**Language**

* Python

**APIs & Libraries**

* GitHub REST API
* Requests
* Python-dotenv

**AI Architecture**

* ReAct Agent Framework

**Development Tools**

* Git
* GitHub
* VS Code

---

# ⚙️ Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd RepoAudit
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file:

```env
GITHUB_TOKEN=your_github_personal_access_token
```

### 4. Run the application

Follow the project workflow to execute repository analysis modules.

---

# 🧪 Example Workflow

Input:

```
GitHub Repository URL
        |
        ▼
RepoAudit Analysis
        |
        ▼
Generated FactSheet
```

Example output:

```json
{
  "language": "Python",
  "frameworks": ["FastAPI"],
  "has_dockerfile": true,
  "has_ci": true,
  "dependencies": [
    "requests",
    "pydantic"
  ]
}
```

---

# 👩‍💻 Contributions

## Payal Pandey

Contributed to the repository analysis pipeline:

### Repository Fetcher

* Implemented GitHub API integration
* Added repository URL parsing
* Retrieved repository files and structure

### Structure Analyzer

* Added detection logic for:

  * Languages
  * Frameworks
  * Docker configuration
  * CI/CD workflows
  * Test directories
  * README sections

### Dependency Parser

* Implemented dependency extraction from project files
* Normalized dependency names by removing version constraints

### Testing

* Validated repository analysis on sample GitHub repositories
* Verified FactSheet generation workflow

---

# 🔮 Roadmap

Future improvements:

* [ ] Advanced code quality metrics
* [ ] Security vulnerability scanning
* [ ] Automated documentation evaluation
* [ ] Multi-language repository support
* [ ] AI-generated improvement suggestions
* [ ] Web dashboard for repository reports

---

# 🤝 Contributors

| Name          | Contribution                                           |
| ------------- | ------------------------------------------------------ |
| Payal Pandey  | Repository analysis tools, dependency parsing, testing |
| Tannu Ahlawat | AI agent architecture and system integration           |

---

# 📄 License

This project is currently developed for educational and research purposes.
