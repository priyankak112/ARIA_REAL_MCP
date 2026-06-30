# ARIA AI Project

A small LangGraph-based assistant for corporate support flows, including knowledge retrieval, IT ticket creation, and human escalation.

## Project Structure

- `main.py` - optional CLI runner for the graph workflow. Not used by the Streamlit app.
- `streamlit_app_pro.py` - primary web UI entry point for Streamlit.
- `graph.py` - builds the workflow graph and routes requests through the classifier and agents.
- `agents/` - contains agent logic:
  - `classifier_agent.py` - classifies intent and confidence.
  - `rag_agent.py` - answers knowledge queries via RAG + LLM.
  - `it_agent.py` - creates complaint tickets and sends email/database notifications.
  - `human_agent.py` - escalates issues to human support.
  - `tool_router.py` - router helper function that chooses the agent based on intent/confidence.
- `schemas/state.py` - shared `AgentState` model passed through the graph.
- `llm_config.py` - configures the shared LLM instance used by the agents.
- `mcp_clients/` - MCP client wrappers for Gmail and SQLite.
- `mcp_servers/` - local MCP servers that actually send email and store records.
- `requirements.txt` - Python dependencies.

## Requirements

- Python 3.10+
- A `.env` file with the following variables:
  - `GOOGLE_API_KEY`
  - `SENDER_EMAIL`
  - `GMAIL_APP_PASSWORD`
  - `IT_SUPPORT_EMAIL`
  - `HUMAN_SUPPORT_EMAIL`
  - `DB_CONNECTION_STRING` (optional)

## Install

```bash
python -m pip install -r requirements.txt
```

## Run the app

### Streamlit UI

```bash
python -m streamlit run streamlit_app_pro.py
```

### Optional CLI mode

```bash
python main.py
```

## How it works

1. The app loads `graph.py` and constructs a `StateGraph`.
2. The first agent is the `classifier_agent`, which labels the request as one of:
   - `knowledge`
   - `complaint`
   - `escalation`
3. The router decides the next agent:
   - `rag_agent` for knowledge questions
   - `it_agent` for IT complaints
   - `human_agent` for escalations or low-confidence classification
4. The selected agent updates `AgentState` and returns a response.
5. `streamlit_app_pro.py` displays responses and stores ticket/activity metadata in session state.

## GitHub upload checklist

Include:

- `*.py` source files
- `requirements.txt`
- `README.md`
- `.gitignore`
- `.streamlit/` only if you have custom Streamlit config that should be shared

Exclude:

- `.env`
- virtual environment folders like `aria_real_mcp/`, `venv/`, or `.venv/`
- `__pycache__/`, `*.pyc`
- generated databases like `*.db`, `*.sqlite3`
- `workflow.png` and local logs
