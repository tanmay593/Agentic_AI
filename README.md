# AI Research and Data Analyst Agent

An AI agent that searches the web, does arithmetic and analyses CSV files, with a chat interface.

**[▶ Open the live demo](https://agenticai-4rggwd2xrzc4cnbdba2jle.streamlit.app/)** (password protected, contact me for access)

## Features
- Web search with sources (Tavily)
- Calculator for `+ - * /`
- CSV upload: summary, group statistics and bar charts
- Conversation memory within a session
- "Agent steps" panel showing which tools were called
- Error messages shown in the page

## How it works
```mermaid
flowchart LR
    U[User] --> A[app.py: Streamlit UI]
    A --> G[agent.py: LangChain agent]
    G --> L[Gemini 3.5 Flash-Lite]
    G --> S[Tavily search]
    G --> C[Calculator]
    G --> D[data_tools.py: CSV tools]
```
The model reads the task, picks a tool, reads the result and repeats until it can answer.

## Project files
| File | Purpose |
|---|---|
| `app.py` | Web interface, password check, file upload, charts |
| `agent.py` | Model, tools, memory, terminal mode |
| `data_tools.py` | CSV analysis tools |
| `requirements.txt` | Python packages |

## Run locally
Needs Python 3.10+, a [Gemini key](https://aistudio.google.com/apikey) and a [Tavily key](https://app.tavily.com).

```bash
pip install -r requirements.txt
export GOOGLE_API_KEY="..."
export TAVILY_API_KEY="..."
export APP_PASSWORD="..."
streamlit run app.py
```
On Windows PowerShell, use `$env:NAME="value"` instead of `export`. For terminal mode, run `python agent.py`.

## Deploy
On [Streamlit Community Cloud](https://share.streamlit.io), select this repo, set the main file to `app.py` and add the three variables above under **Secrets**.

## Design choices
- The CSV tools run fixed pandas operations, so the model cannot execute arbitrary code.
- The calculator parses expressions instead of using `eval`.
- API keys stay on the server, and a password limits use of the free quotas.


## Photos and Videos
Initial Main UI:
<img width="1093" height="577" alt="main" src="https://github.com/user-attachments/assets/d9e0d60a-8479-40f9-8e3f-dc38b6d0507e" />

Agent Steps:
<img width="1037" height="257" alt="agent_steps" src="https://github.com/user-attachments/assets/aba5e8b6-8da6-4656-bbb1-0e6985cb6bf5" />

Runtime Video:
https://github.com/user-attachments/assets/850525a4-51be-4a67-b040-278823d450cd


## Problems solved
- Replaced the deprecated LangGraph `create_react_agent` with LangChain `create_agent`.
- Moved from OpenAI to Gemini after a retired model and then no API credit.
- Cleaned up Gemini's raw response blocks in terminal output.

## Limitations and next steps
- Memory is lost when the session or server restarts.
- Charts are bar charts only.
- Do not upload private data: free-tier Gemini content may be used to improve Google's products.
- Next: an evaluation set measuring accuracy and speed, and an MCP tool.
