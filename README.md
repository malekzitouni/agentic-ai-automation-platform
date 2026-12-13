# Agentic AI Automation Platform

An end-to-end AI research automation system built with **LangGraph, LangChain, Google Gemini, Model Context Protocol (MCP), Tavily, n8n, and Google Drive**.

The platform transforms a natural-language research question into a structured research report through a coordinated AI workflow, with optional automated report delivery to Google Drive through n8n.

<p align="center">

**From a research question to an AI-generated, structured, and stored report.**

</p>

<p align="center">

[**🚀 Live Demo — Try the Application**](https://agentic-ai-automation-platform-zmdkankavvmcatbzxcabbo.streamlit.app/) · [GitHub Repository](https://github.com/malekzitouni/agentic-ai-automation-platform)

</p>

---

## Project Overview

### Objective

The objective of this project is to design and implement an extensible agentic AI system capable of automating a complete research workflow.

Instead of relying on a single LLM prompt to perform every task, the platform separates the process into specialized AI components, each with a clearly defined responsibility.

The workflow automates the following stages:

1. Retrieve relevant information from the web.
2. Analyze and interpret the collected information.
3. Generate a structured research report.
4. Optionally deliver the report to Google Drive through an n8n automation workflow.

The project explores how LLMs, external tools, agent orchestration, standardized tool communication, and automation services can work together in a practical application.

### Key Capabilities

- Specialized AI components for research, analysis, and report generation.
- LLM-powered research using Google Gemini.
- External web search through Tavily.
- MCP-based tool integration using STDIO transport.
- Stateful workflow orchestration with LangGraph.
- Structured AI outputs validated through Pydantic.
- Live execution updates through a Streamlit interface.
- n8n webhook integration for report automation.
- Google Drive integration for report storage in local execution.
- Centralized configuration and structured application logging.
- Cloud deployment using Streamlit Community Cloud.

---

## System Architecture

<img width="1536" height="1024" alt="Agentic AI Automation Architecture" src="https://github.com/user-attachments/assets/6405a6ae-1f98-4203-9a5c-cecc7097e039" />

### Architecture Overview

The platform follows a sequential workflow orchestrated by LangGraph.

```mermaid
flowchart TD
    A["User Research Question"] --> B["Streamlit Interface"]
    B --> C["LangGraph Orchestrator"]

    C --> D["Research Agent"]
    D --> E["LangChain + Gemini"]
    D --> F["MCP Client"]
    F <-->|"STDIO / MCP"| G["MCP Research Server"]
    G --> H["Tavily Web Search"]
    H --> G
    G --> F
    F --> D

    D --> I["Research Findings"]
    I --> J["Analysis Node"]
    J --> K["Analysis Agent"]

    K --> L["Report Node"]
    L --> M["Report Agent"]
    M --> N["Pydantic ResearchReport"]

    N --> O["Save to Drive Node"]
    O --> P["Python n8n Client"]
    P --> Q["n8n Webhook"]
    Q --> R["Google Drive"]

    N --> S["Streamlit Results"]
```

### Architecture Components

| Component | Technology | Responsibility |
|---|---|---|
| User interface | Streamlit | User interaction and execution monitoring |
| LLM | Google Gemini | Research, analysis, and report generation |
| Agent framework | LangChain | Agent creation and tool integration |
| Orchestration | LangGraph | Stateful workflow and execution control |
| Tool communication | MCP | Standardized communication with external tools |
| Web search | Tavily | External information retrieval |
| MCP transport | STDIO | Communication between the Python application and MCP server |
| Structured output | Pydantic | Research report schema and validation |
| Automation | n8n | Webhook processing and Google Drive integration |
| Storage | Google Drive | Persistent report storage |
| Configuration | python-dotenv | Environment-based configuration |
| Logging | Python logging | Execution tracking and error diagnostics |

---

## Live Demo

<p align="center">

**[🚀 Open the Live Application](https://agentic-ai-automation-platform-zmdkankavvmcatbzxcabbo.streamlit.app/)**

</p>

The application is deployed on Streamlit Community Cloud and allows users to submit research questions and generate AI-powered research reports directly through their browser.

### 1. Application Interface

<img width="1597" height="782" alt="Streamlit Application Interface" src="https://github.com/user-attachments/assets/ba6b5638-0ef2-4e60-bfd0-642492db936e" />

<img width="1877" height="810" alt="Research Application Interface" src="https://github.com/user-attachments/assets/a1ca6ebf-4384-45a1-95b4-fdbe0ba74d2c" />

The Streamlit interface allows users to submit research questions and monitor the execution of the agentic workflow.

### 2. n8n Automation Workflow

<img width="1177" height="452" alt="n8n Automation Workflow" src="https://github.com/user-attachments/assets/6e686908-50db-4170-aca2-1d9b89000e9c" />

The n8n workflow receives the generated report, processes the payload, and stores the result in Google Drive.

### 3. Generated Google Drive Reports

<img width="1240" height="531" alt="Generated Google Drive Reports" src="https://github.com/user-attachments/assets/4371166a-b82e-4ea0-903a-5deffd9f3318" />

Examples of generated research reports stored in Google Drive.

**Deployment note:** The live Streamlit application supports research, analysis, and report generation. Google Drive automation is currently configured for local execution because the n8n instance runs locally. A publicly accessible n8n deployment is required to enable this integration from the cloud application.

---

## Multi-Agent System

The platform separates the research process into three specialized components.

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

The Research Agent interacts with external search capabilities through MCP rather than directly implementing web-search logic inside the agent.

### 2. Analysis Agent

**Role:** Interpretation and critical analysis.

**Technology:** Python and Google Gemini.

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

**Technology:** Google Gemini, LangChain, Pydantic.

Responsibilities:

- Combine the original research and analytical findings.
- Organize information into a consistent report.
- Generate a structured response conforming to the `ResearchReport` schema.
- Preserve source URLs.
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

The project implements the **Model Context Protocol (MCP)** to expose research capabilities through a dedicated MCP server.

### Why MCP?

MCP provides a standardized way for AI applications to discover and invoke external tools without tightly coupling the agent to each tool implementation.

In this project:

- The MCP server is implemented in `mcp_servers/research_server.py`.
- The MCP client is managed through LangChain's `MCPAdapter`.
- Communication uses STDIO transport.
- The server exposes three tools:

| MCP Tool | Description |
|---|---|
| `search_web` | Retrieves web information through Tavily. |
| `analyze_text` | Exposes research analysis functionality. |
| `generate_research_report` | Exposes structured report generation functionality. |

**Current implementation:** The LangGraph workflow connects the Research Agent to the `search_web` MCP tool. Analysis and report generation are executed through their respective LangGraph nodes. The other MCP tools are exposed capabilities but are not separate execution steps in the current graph.

This architecture makes it possible to extend the tool ecosystem without redesigning the complete application.

---

## Workflow Execution: End-to-End

The workflow is implemented as a LangGraph state graph with sequential execution.

### Phase 1 — User Input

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

### Phase 4 — Structured Report Generation

The Report Agent receives both the research and analysis outputs.

It generates a structured `ResearchReport` using Gemini and Pydantic validation.

The final report contains:

- Topic
- Summary
- Key findings
- Sources
- Conclusion

### Phase 5 — External Automation and Storage

The Python n8n client serializes the report into JSON and sends it to the configured n8n webhook.

The n8n workflow processes the incoming payload and uses its Google Drive integration to store the generated report.

This integration is available when a reachable n8n webhook is configured.

### Phase 6 — Result Presentation

LangGraph streams node-completion updates to the Streamlit interface.

The interface displays the generated outputs and the n8n response.

The workflow state retains the question, research, analysis, structured report, and automation response.

---

## Stateful Orchestration with LangGraph

LangGraph coordinates the execution of the agents and maintains shared state throughout the workflow.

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
Save to Drive Node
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

The implementation incorporates several software engineering practices.

### Configuration Management

Application configuration is centralized in environment variables.

Example:

```env
APP_ENV=development
LOG_LEVEL=INFO

GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key

N8N_WEBHOOK_URL=http://localhost:5678/webhook/research_report
N8N_TIMEOUT=60
```

API credentials are stored in `.env` rather than hardcoded in application scripts.

### Structured Logging

A centralized logger records workflow execution events, including:

- Agent execution start and completion.
- MCP tool discovery.
- n8n request status.
- Workflow failures and exception tracebacks.

### Error Handling

The workflow validates required inputs and intermediate outputs.

The n8n client handles network timeouts, connection errors, HTTP errors, and other request exceptions.

### Data Serialization

Pydantic report objects are converted into JSON-compatible data before transmission to n8n.

### Modular Architecture

The application separates agents, orchestration, MCP servers, integrations, schemas, tools, and user-interface code into dedicated modules.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming language | Python |
| Generative AI | Google Gemini |
| Agent development | LangChain |
| Workflow orchestration | LangGraph |
| Tool protocol | Model Context Protocol (MCP) |
| Web search | Tavily |
| Structured data validation | Pydantic |
| Automation | n8n |
| Cloud storage | Google Drive |
| User interface | Streamlit |
| Containerization | Docker |
| Configuration | python-dotenv |
| Logging | Python logging |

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

### 1. Clone the Repository

```bash
git clone https://github.com/malekzitouni/agentic-ai-automation-platform.git

cd agentic-ai-automation-platform
```

### 2. Create a Virtual Environment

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

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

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

**Never commit `.env` or expose API keys in the repository.**

### 5. Start n8n (Optional)

Start a local n8n service using Docker:

```bash
docker run -it --rm \
  -p 5678:5678 \
  -v n8n_data:/home/node/.n8n \
  docker.n8n.io/n8nio/n8n
```

Open:

http://localhost:5678

Configure the webhook workflow and Google Drive credentials, then activate the workflow.

### 6. Run the Streamlit Application

```bash
streamlit run ui/app.py
```

Open the local interface:

http://localhost:8501

Enter a research question and launch the workflow.

### 7. Run the Research Workflow Directly (Optional)

```bash
python -m orchestration.graph
```

---

## Deployment

The application is deployed on **Streamlit Community Cloud**.

- **Live Demo:** [Open Agentic AI Automation Platform](https://agentic-ai-automation-platform-zmdkankavvmcatbzxcabbo.streamlit.app/)
- **Platform:** Streamlit Community Cloud
- **Repository:** [malekzitouni/agentic-ai-automation-platform](https://github.com/malekzitouni/agentic-ai-automation-platform)
- **Branch:** `main`
- **Entry point:** `ui/app.py`

API credentials are configured securely through Streamlit Community Cloud Secrets rather than committed to the repository.

The cloud deployment currently supports the research, analysis, and report-generation workflow. The n8n and Google Drive integration requires a publicly accessible n8n webhook and is currently configured for local execution.

---

## Future Improvements

Potential next steps for the platform include:

- Expand MCP tool usage across the complete workflow.
- Deploy n8n to a publicly accessible environment.
- Verify successful Google Drive file creation using the returned file ID.
- Introduce retry mechanisms with exponential backoff.
- Add persistent execution history and workflow monitoring.
- Introduce more specialized agents and dynamic task routing.
- Implement human-in-the-loop approval before external actions.
- Improve memory and context management.
- Add automated testing of agent behavior and workflow recovery.
- Improve observability and execution monitoring.

---

## Author

**Malek Zitouni**

AI Engineer | Applied AI, LLMs, Agentic Systems and Automation

- **GitHub:** [malekzitouni](https://github.com/malekzitouni)
- **LinkedIn:** [Add your LinkedIn profile URL]
- **Live Demo:** [Agentic AI Automation Platform](https://agentic-ai-automation-platform-zmdkankavvmcatbzxcabbo.streamlit.app/)

---

*This project explores practical agentic AI engineering by combining specialized LLM components, standardized tool interoperability, stateful orchestration, and workflow automation into an end-to-end application.*
