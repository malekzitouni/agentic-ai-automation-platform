
import sys
import asyncio
import json
from pathlib import Path
from typing import Any

import streamlit as st
import os
# Load Streamlit Cloud secrets into environment variables.
for key in ("GOOGLE_API_KEY", "TAVILY_API_KEY", "N8N_WEBHOOK_URL", "N8N_TIMEOUT"):
    try:
        if key in st.secrets:
            os.environ[key] = str(st.secrets[key])
    except Exception:
        # Local execution may not have Streamlit secrets configured.
        pass
# ============================================================
# 1. PROJECT IMPORTS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from orchestration.graph import stream_research_workflow


# ============================================================
# 2. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Agentic AI Automation Platform",
    page_icon="🤖",
    layout="wide"
)


# ============================================================
# 3. HELPER FUNCTIONS
# ============================================================

def convert_output(value: Any):

    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")

    if isinstance(value, (dict, list)):
        return value

    return str(value)


def display_output(container, value):

    converted = convert_output(value)

    if isinstance(converted, (dict, list)):
        container.json(converted)
    else:
        container.markdown(str(converted))


def get_drive_response(result: dict):

    """
    Extract the response returned by the n8n node.
    """

    return result.get("n8n_response") or {}


def find_drive_link(response: Any):

    """
    Try to find a Google Drive URL in the n8n response.
    Supports common response structures.
    """

    if not isinstance(response, dict):
        return None

    # Direct link fields.
    for key in ("webViewLink", "url", "link", "fileUrl"):
        if response.get(key):
            return response[key]

    # Search nested response objects.
    for key in ("response", "data", "file"):
        nested = response.get(key)

        if isinstance(nested, dict):
            link = find_drive_link(nested)

            if link:
                return link

    return None


# ============================================================
# 4. WORKFLOW CONFIGURATION
# ============================================================

node_names = [
    "research",
    "analysis",
    "report",
    "save_to_drive"
]

node_titles = {
    "research": "🔍 Research Agent",
    "analysis": "🧠 Analysis Agent",
    "report": "📄 Report Agent",
    "save_to_drive": "☁️ Google Drive / n8n"
}

node_descriptions = {
    "research": "LangChain + Gemini + MCP",
    "analysis": "Gemini Analysis",
    "report": "Pydantic Structured Output",
    "save_to_drive": "Python + n8n + Google Drive"
}


# ============================================================
# 5. DYNAMIC GRAPH VISUALIZATION
# ============================================================

def render_workflow_graph(graph_container, statuses):

    colors = {
        "pending": "#E5E7EB",
        "running": "#93C5FD",
        "completed": "#86EFAC",
        "failed": "#FCA5A5"
    }

    graph = """
    digraph Workflow {

        rankdir=TB;

        graph [
            bgcolor="transparent",
            nodesep=0.6,
            ranksep=0.7
        ];

        node [
            shape=box,
            style="rounded,filled",
            fontname="Arial",
            fontsize=11,
            margin=0.25,
            color="#64748B",
            penwidth=1.5
        ];

        edge [
            color="#94A3B8",
            penwidth=2,
            arrowsize=0.8
        ];

        START [
            label="USER INPUT\\nResearch Question",
            fillcolor="#DBEAFE"
        ];

        END [
            label="FINAL REPORT\\nSaved to Google Drive",
            fillcolor="#DCFCE7"
        ];
    """

    for node in node_names:

        color = colors[statuses[node]]

        label = (
            node_titles[node]
            + "\\n"
            + node_descriptions[node]
        )

        graph += f"""
        {node.upper()} [
            label="{label}",
            fillcolor="{color}"
        ];
        """

    graph += """
        START -> RESEARCH;
        RESEARCH -> ANALYSIS;
        ANALYSIS -> REPORT;
        REPORT -> SAVE_TO_DRIVE;
        SAVE_TO_DRIVE -> END;
    }
    """

    graph_container.graphviz_chart(
        graph,
        use_container_width=True
    )


# ============================================================
# 6. HEADER
# ============================================================

st.title("🤖 Agentic AI Automation Platform")

st.caption(
    "Generic AI research automation powered by "
    "LangGraph, LangChain, Gemini, MCP, n8n and Google Drive."
)

st.divider()


# ============================================================
# 7. SIDEBAR
# ============================================================

with st.sidebar:

    st.header("System Architecture")

    st.markdown("""
    **Orchestration:** LangGraph

    **AI Framework:** LangChain

    **LLM:** Gemini

    **Tool Protocol:** MCP

    **Transport:** STDIO

    **Automation:** n8n

    **Storage:** Google Drive

    **Interface:** Streamlit
    """)

    st.divider()

    st.subheader("Workflow Nodes")

    for node in node_names:
        st.markdown(
            f"- {node_titles[node]}"
        )

    st.divider()

    st.info(
        "The Research Agent uses the MCP search_web tool."
    )

    st.caption(
        "Execution: Sequential"
    )


# ============================================================
# 8. WORKFLOW ARCHITECTURE
# ============================================================

st.header("Workflow Architecture")

st.caption(
    "Four connected nodes execute automatically for every question."
)

initial_statuses = {
    node: "pending"
    for node in node_names
}

if "node_statuses" not in st.session_state:
    st.session_state["node_statuses"] = initial_statuses.copy()

graph_placeholder = st.empty()

render_workflow_graph(
    graph_placeholder,
    st.session_state["node_statuses"]
)

st.caption(
    "Gray: Pending | Blue: Running | "
    "Green: Completed | Red: Failed"
)

st.divider()


# ============================================================
# 9. USER INPUT
# ============================================================

st.header("Run Research Workflow")

question = st.text_area(
    "Enter your research question:",
    placeholder=(
        "Example: Research the latest developments "
        "in Agentic AI and multi-agent systems."
    ),
    height=120,
    key="research_question"
)

run_button = st.button(
    "🚀 Run Research",
    type="primary",
    use_container_width=True
)


# ============================================================
# 10. LIVE EXECUTION DASHBOARD
# ============================================================

if run_button:

    if not question.strip():

        st.warning("Please enter a research question.")

    else:

        # Reset previous execution.
        st.session_state.pop("workflow_result", None)
        st.session_state.pop("workflow_question", None)

        statuses_state = {
            node: "pending"
            for node in node_names
        }

        st.session_state["node_statuses"] = statuses_state.copy()

        render_workflow_graph(
            graph_placeholder,
            statuses_state
        )

        st.divider()
        st.header("Live Execution")

        # Four execution panels.
        columns = st.columns(4)

        status_placeholders = {}
        output_placeholders = {}

        for index, node in enumerate(node_names):

            with columns[index]:

                with st.container(border=True):

                    st.subheader(node_titles[node])

                    st.caption(node_descriptions[node])

                    status_placeholders[node] = st.empty()

                    status_placeholders[node].info(
                        "⏳ Pending"
                    )

                    output_placeholders[node] = st.empty()

        active_node = {"name": None}

        try:

            async def execute_stream():

                async for event in stream_research_workflow(question):

                    event_type = event["type"]

                    # ----------------------------------------
                    # NODE COMPLETED
                    # ----------------------------------------

                    if event_type == "node_completed":

                        node = event["node"]
                        output = event["output"]

                        # Mark current node as completed.
                        statuses_state[node] = "completed"
                        active_node["name"] = None

                        status_placeholders[node].success(
                            "✅ Completed"
                        )

                        # Display node output.
                        with output_placeholders[node].container():

                            with st.expander(
                                "View output",
                                expanded=False
                            ):

                                display_output(
                                    st,
                                    output
                                )

                        # Activate next node.
                        current_index = node_names.index(node)

                        if current_index + 1 < len(node_names):

                            next_node = node_names[current_index + 1]

                            statuses_state[next_node] = "running"
                            active_node["name"] = next_node

                            status_placeholders[next_node].warning(
                                "🔄 Running..."
                            )

                        # Update workflow graph.
                        render_workflow_graph(
                            graph_placeholder,
                            statuses_state
                        )

                    # ----------------------------------------
                    # WORKFLOW COMPLETED
                    # ----------------------------------------

                    elif event_type == "workflow_completed":

                        return event["result"]

                return None

            # Mark first node as running.
            statuses_state["research"] = "running"
            active_node["name"] = "research"

            status_placeholders["research"].warning(
                "🔄 Running..."
            )

            render_workflow_graph(
                graph_placeholder,
                statuses_state
            )

            # Execute asynchronous LangGraph workflow.
            final_result = asyncio.run(execute_stream())

            if final_result is None:

                raise RuntimeError(
                    "Workflow finished without a result."
                )

            # Store execution results.
            st.session_state["workflow_result"] = final_result
            st.session_state["workflow_question"] = question
            st.session_state["node_statuses"] = statuses_state.copy()

            st.success(
                "🎉 Research workflow completed successfully!"
            )

        except Exception as error:

            failed_node = active_node["name"]

            if failed_node:

                statuses_state[failed_node] = "failed"

                status_placeholders[failed_node].error(
                    "❌ Failed"
                )

            st.session_state["node_statuses"] = statuses_state.copy()

            render_workflow_graph(
                graph_placeholder,
                statuses_state
            )

            st.error(
                f"Workflow execution failed: {error}"
            )

            with st.expander("Technical error details"):
                st.exception(error)


# ============================================================
# 11. EXECUTION SUMMARY
# ============================================================

if st.session_state.get("workflow_result"):

    result = st.session_state["workflow_result"]

    st.divider()

    st.header("📊 Execution Summary")

    completed_count = sum(
        status == "completed"
        for status in st.session_state["node_statuses"].values()
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Nodes",
        len(node_names)
    )

    col2.metric(
        "Completed Nodes",
        completed_count
    )

    col3.metric(
        "Execution Status",
        "Successful" if completed_count == len(node_names)
        else "Incomplete"
    )

    st.markdown("**Research Question**")

    st.info(
        st.session_state["workflow_question"]
    )


# ============================================================
# 12. FINAL RESEARCH REPORT
# ============================================================

if st.session_state.get("workflow_result"):

    result = st.session_state["workflow_result"]

    st.divider()

    st.header("📄 Final Research Report")

    report = convert_output(result["report"])

    st.json(report)

    report_json = json.dumps(
        report,
        indent=2,
        ensure_ascii=False,
        default=str
    )

    st.download_button(
        label="⬇️ Download Report as JSON",
        data=report_json,
        file_name="research_report.json",
        mime="application/json"
    )


# ============================================================
# 13. GOOGLE DRIVE INTEGRATION RESULT
# ============================================================

if st.session_state.get("workflow_result"):

    result = st.session_state["workflow_result"]

    st.divider()

    st.header("☁️ Google Drive Storage")

    drive_status = result.get("drive_status")
    n8n_response = get_drive_response(result)

    if drive_status == "saved":

        st.success(
            "Research report successfully sent to n8n."
        )

    else:

        st.warning(
            "No Google Drive save confirmation was returned."
        )

    # Display the n8n response.
    with st.expander("View n8n response", expanded=True):

        display_output(
            st,
            n8n_response
        )

    # Display Drive link if n8n returned one.
    drive_link = find_drive_link(n8n_response)

    if drive_link:

        st.link_button(
            "📂 Open Research Report in Google Drive",
            drive_link,
            use_container_width=True
        )

    else:

        st.caption(
            "A direct Google Drive link will appear here "
            "once the Respond to Webhook node returns webViewLink."
        )
