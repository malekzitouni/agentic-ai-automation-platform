# Agentic AI Automation Platform

An end-to-end AI research automation system built with **LangGraph, LangChain, Google Gemini, Model Context Protocol (MCP), Tavily, n8n, and Google Drive**.

The platform transforms a natural-language research question into a structured research report through a coordinated multi-agent workflow, then automatically sends the result to Google Drive.

<p align="center">

**From a research question to an AI-generated, structured, and stored report.**

</p>

---

## Project Overview

### Objective

The objective of this project is to design and implement an extensible agentic AI system capable of automating a complete research workflow.

Instead of relying on a single LLM prompt to perform every task, the platform separates the process into specialized AI agents, each with a clearly defined responsibility.

The agents collaborate through a stateful orchestration workflow:

1. Retrieve relevant information from the web.
2. Analyze and interpret the collected information.
3. Generate a structured research report.
4. Automatically deliver the report to Google Drive through an n8n automation workflow.

The project explores how LLMs, tools, agent orchestration, standardized tool communication, and external automation services can work together in a practical application.

### Key capabilities

- Multi-agent architecture with specialized responsibilities.
- LLM-powered research using Google Gemini.
- External web search through Tavily.
- MCP-based tool integration using STDIO transport.
- Stateful workflow orchestration with LangGraph.
- Structured AI outputs validated through Pydantic.
- Live execution updates through a Streamlit interface.
- Automated report delivery using an n8n webhook.
- Google Drive integration for report storage.
- Centralized configuration and structured application logging.

---
## System Architecture
<img width="1536" height="1024" alt="Agentic AI Automation Architecture" src="https://github.com/user-attachments/assets/6405a6ae-1f98-4203-9a5c-cecc7097e039" />


## Live Demo

**Application interface:**  

<img width="1597" height="782" alt="Screenshot 2026-12-13 193437" src="https://github.com/user-attachments/assets/ba6b5638-0ef2-4e60-bfd0-642492db936e" />

<img width="1877" height="810" alt="Screenshot 2026-12-13 193421" src="https://github.com/user-attachments/assets/a1ca6ebf-4384-45a1-95b4-fdbe0ba74d2c" />



**GitHub repository:** https://github.com/malekzitouni/agentic-ai-automation-platform



#### 1. Application interface


The Streamlit interface allows users to submit research questions and monitor the execution of the agentic workflow.

#### 2. Workflow execution



Live visualization of the research, analysis, report-generation, and storage phases.

#### 3. n8n automation workflow

<img width="1177" height="452" alt="Screenshot 2026-12-13 193750" src="https://github.com/user-attachments/assets/6e686908-50db-4170-aca2-1d9b89000e9c" />

The n8n workflow receives the generated report, processes the payload, and stores the result in Google Drive.

#### 4. Generated Google Drive reports

<img width="1240" height="531" alt="Screenshot 2026-12-13 193855" src="https://github.com/user-attachments/assets/4371166a-b82e-4ea0-903a-5deffd9f3318" />

Examples of automatically generated research reports stored in Google Drive.

---

## System Architecture

The platform follows a sequential multi-agent architecture orchestrated by LangGraph.

```mermaid
flowchart TD
    A["User submits research question"]
    B["Streamlit Interface"]
    C["LangGraph Orchestrator"]
    D["Research Agent"]
    E["MCP Client"]
    F["MCP Research Server"]
    G["Tavily Web Search"]
    H["Analysis Agent"]
    I["Report Agent"]
    J["Pydantic ResearchReport"]
    K["Python n8n Client"]
    L["n8n Webhook"]
    M["Google Drive"]
    N["Final result displayed in Streamlit"]

    A --> B
    B --> C
    C --> D
    D --> E
    E <-->|"STDIO / MCP"| F
    F --> G
    G --> F
    F --> E
    E --> D
    D --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> L
    L --> K
    K --> C
    C --> N
```

### Architecture components

| Component | Technology | Responsibility |
|---|---|---|
| User interface | Streamlit | User interaction and execution monitoring |
| LLM | Google Gemini | Reasoning, research, analysis and report generation |
| Agent framework | LangChain | Agent creation and tool integration |
| Orchestration | LangGraph | Stateful workflow and execution control |
| Tool communication | MCP | Standardized communication between the agent and research tools |
| Web search | Tavily | External information retrieval |
| MCP transport | STDIO | Communication between the Python application and MCP server |
| Structured output | Pydantic | Research report schema and validation |
| Automation | n8n | Webhook processing and Google Drive integration |
| Storage | Google Drive | Persistent report storage |
| Configuration | python-dotenv | Environment-based configuration |
| Logging | Python logging | Execution tracking and error diagnostics |

---

## Multi-Agent System

The platform separates the research process into three specialized agents.

### 1. Research Agent

**Role:** Information retrieval and research.

**Technology:** LangChain, Google Gemini, MCP, Tavily.

Responsibilities:

- Understand the user's research question.
- Identify relevant information to retrieve.
- Invoke the MCP `search_web` tool.
- Retrieve information from external web sources through Tavily.
- Preserve source titles, URLs, and relevant content.
- Produce a comprehensive research summary.

The Research Agent interacts with external capabilities through MCP rather than directly implementing web-search logic inside the agent.

### 2. Analysis Agent

**Role:** Interpretation and critical analysis.

**Technology:** LangChain and Google Gemini.

Responsibilities:

- Examine the research findings.
- Identify the most important insights.
- Compare technologies, approaches, and methodologies.
- Identify advantages and limitations.
- Detect missing or potentially conflicting information.
- Produce a clear analytical synthesis.

This separation allows the research and interpretation stages to be handled independently.

### 3. Report Agent

**Role:** Structured report generation.

**Technology:** Google Gemini, LangChain structured output, Pydantic.

Responsibilities:

- Combine the original research and analytical findings.
- Organize the information into a consistent report.
- Generate a structured response conforming to the `ResearchReport` schema.
- Preserve the source URLs.
- Produce a final conclusion.

The report follows a Pydantic schema:

```python
class ResearchReport(BaseModel):
    topic: str
    summary: str
    key_findings: list[str]
    sources: list[str]
    conclusion: str
```

Using structured output makes the result easier to validate, serialize, display, and transmit to external services.

---

## MCP Integration

The project implements the Model Context Protocol (MCP) to expose research capabilities through a dedicated MCP server.

### Why MCP?

MCP provides a standardized way for AI applications to discover and invoke external tools without tightly coupling the agent to each tool implementation.

In this project:

- The MCP server is implemented in `mcp_servers/research_server.py`.
- The MCP client is managed through `MCPAdapter`.
- Communication uses STDIO transport.
- The server exposes the following tools:
  - `search_web`: retrieves web information through Tavily.
  - `analyze_text`: invokes the analysis functionality.
  - `generate_research_report`: generates a structured report.

The current LangGraph workflow connects the Research Agent to the `search_web` MCP tool. The other server tools are exposed capabilities and are not separate execution steps in the current graph.

This architecture makes it possible to extend the tool ecosystem without redesigning the complete application.

---

## Workflow Execution: End-to-End

The workflow is implemented as a LangGraph state graph with sequential execution.

### Phase 1 — User input

The user submits a natural-language research question through the Streamlit interface.

The application validates the input and starts the workflow.

### Phase 2 — Research

The Research Agent receives the question and invokes the MCP-connected `search_web` tool.

Tavily retrieves relevant web information, including source titles, URLs, and content.

The resulting research summary is added to the shared workflow state.

### Phase 3 — Analysis

The Analysis Agent receives the research output and performs a deeper interpretation.

It extracts key findings, compares approaches, and identifies relevant limitations.

The analysis is added to the shared state.

### Phase 4 — Structured report generation

The Report Agent receives both the research and analysis outputs.

It generates a structured `ResearchReport` using Gemini and Pydantic validation.

The final report contains:

- Topic
- Summary
- Key findings
- Sources
- Conclusion

### Phase 5 — External automation and storage

The Python n8n client serializes the report into JSON and sends it to the configured n8n webhook.

The n8n workflow processes the incoming payload and uses its Google Drive integration to store the generated report.

### Phase 6 — Result presentation

LangGraph streams node-completion updates to the Streamlit interface.

The interface displays the generated outputs and the n8n response.

The workflow state retains the question, research, analysis, structured report, and automation response.

---

## Stateful Orchestration with LangGraph

LangGraph is responsible for coordinating the execution of the agents and maintaining a shared state throughout the workflow.

The graph follows this execution sequence:

```text
START
  |
  v
Research Agent
  |
  v
Analysis Agent
  |
  v
Report Agent
  |
  v
Save to Google Drive
  |
  v
END
```

The shared state is defined using a Python `TypedDict`:

```python
class ResearchState(TypedDict):
    question: str
    research: str | None
    analysis: str | None
    report: ResearchReport | None
    n8n_response: dict[str, Any] | None
    drive_status: str | None
```

Each node reads the information it needs and returns its updates to the graph.

This design provides:

- Explicit workflow stages.
- Shared state between agents.
- Separation of responsibilities.
- Sequential execution control.
- Streaming execution updates.
- Centralized workflow error handling.

---

## n8n and Google Drive Automation

The platform integrates with n8n to separate AI orchestration from external business automation.

The Python application sends a JSON payload to an n8n webhook containing:

```json
{
  "question": "User research question",
  "research": "Research findings",
  "analysis": "Analytical synthesis",
  "report": {
    "topic": "Research topic",
    "summary": "Research summary",
    "key_findings": [],
    "sources": [],
    "conclusion": "Final conclusion"
  }
}
```

The n8n workflow receives this data and handles the Google Drive storage operation.

**Benefits of this integration:**

- Decouples the AI workflow from the storage provider.
- Enables visual automation design.
- Makes it easier to add future integrations.
- Keeps the Python application focused on AI orchestration.
- Provides a reusable webhook-based integration pattern.

---

## Engineering Practices

The implementation also incorporates several software engineering practices.

### Configuration management

Application configuration is centralized in environment variables.

Example:

```env
APP_ENV=development
LOG_LEVEL=INFO

N8N_WEBHOOK_URL=http://localhost:5678/webhook/research_report
N8N_TIMEOUT=60
```

API credentials are stored in `.env` rather than hardcoded in application scripts.

### Structured logging

A centralized logger is used to record workflow execution events, including:

- Agent execution start and completion.
- MCP tool discovery.
- n8n request status.
- Workflow failures and exception tracebacks.

### Error handling

The workflow validates required inputs and intermediate outputs.

The n8n client handles network timeouts, connection errors, HTTP errors, and other request exceptions.

### Data serialization

Pydantic report objects are converted into JSON-compatible data before transmission to n8n.

### Modular architecture

The application separates agents, orchestration, MCP servers, integrations, schemas, skills, and user-interface code into dedicated modules.

---

## Technology Stack

**Programming language:** Python

**Generative AI:** Google Gemini

**Agent development:** LangChain

**Multi-agent orchestration:** LangGraph

**Tool protocol:** Model Context Protocol (MCP)

**Web search:** Tavily

**Structured data validation:** Pydantic

**Automation:** n8n

**Cloud storage:** Google Drive

**User interface:** Streamlit

**Containerization:** Docker (for local n8n deployment)

**Configuration:** python-dotenv

---

## Project Structure

```text
agentic-ai-automation-platform/
│
├── agents/
│   ├── research_agent.py
│   ├── analysis_agent.py
│   └── report_agent.py
│
├── orchestration/
│   ├── graph.py
│   └── state.py
│
├── mcp_servers/
│   └── research_server.py
│
├── mcp_clients/
│   └── research_client.py
│
├── integrations/
│   └── n8n_client.py
│
├── schemas/
│   └── research_schema.py
│
├── skills/
│   ├── loader.py
│   └── web_research/
│       └── SKILL.md
│
├── tools/
│   └── web_search.py
│
├── utils/
│   ├── __init__.py
│   └── logger.py
│
├── ui/
│   └── app.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/malekzitouni/agentic-ai-automation-platform.git

cd agentic-ai-automation-platform
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key

APP_ENV=development
LOG_LEVEL=INFO

N8N_WEBHOOK_URL=http://localhost:5678/webhook/research_report
N8N_TIMEOUT=60
```

Replace the example values with your own credentials.

Never commit `.env` or expose API keys in the repository.

### 5. Start n8n

Start the local n8n service using Docker:

```bash
docker run -it --rm \
  -p 5678:5678 \
  -v n8n_data:/home/node/.n8n \
  docker.n8n.io/n8nio/n8n
```

Open:

http://localhost:5678

Configure the webhook workflow and Google Drive credentials, then activate the workflow.

### 6. Run the Streamlit application

```bash
streamlit run ui/app.py
```

Open the local interface:

http://localhost:8501

Enter a research question and launch the workflow.

---

## Future Improvements

Potential next steps for the platform include:

- Retry mechanisms with exponential backoff for transient failures.
- Verification of successful Google Drive file creation using the returned file ID.
- Persistent execution history and workflow monitoring.
- More specialized agents and dynamic task routing.
- Human-in-the-loop approval before external actions.
- Advanced memory and context management.
- Automated testing of agent behavior and workflow recovery.
- Deployment of the application and supporting services to cloud infrastructure.

---
## Deployment

The application is deployed on **Streamlit Community Cloud**.

- **Platform:** Streamlit Community Cloud
- **Repository:** [agentic-ai-automation-platform](https://github.com/malekzitouni/agentic-ai-automation-platform)
- **Branch:** `main`
- **Entry point:** `ui/app.py`

API credentials are configured securely through Streamlit Community Cloud Secrets.

## Author

**Malek Zitouni**

AI Engineer | Applied AI, LLMs, Agentic Systems and Automation

GitHub: https://github.com/malekzitouni

LinkedIn: [Add your LinkedIn profile URL]

---

*This project is an exploration of practical agentic AI engineering, combining specialized LLM agents, tool interoperability, stateful orchestration, and workflow automation into one end-to-end application.*
