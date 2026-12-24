import os
import uuid

import pandas as pd
import streamlit as st

from agent import build_agent
from data_tools import make_data_tools

st.title("AI Research Agent")

# Stops strangers from spending your API credits
password = os.environ.get("APP_PASSWORD")
if not password or st.text_input("Password", type="password") != password:
    st.stop()

file = st.file_uploader("Upload a CSV (optional)", type="csv")
file_id = file.file_id if file else None

# A new or removed file starts a fresh chat
if "agent" not in st.session_state or st.session_state.file_id != file_id:
    charts, tools = [], []
    if file:
        try:
            tools = make_data_tools(pd.read_csv(file), charts)
        except (ValueError, UnicodeDecodeError) as e:
            st.error(f"Couldn't read that CSV: {e}")
            st.stop()
    st.session_state.agent = build_agent(tools)
    st.session_state.charts = charts
    st.session_state.file_id = file_id
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.history = []

for role, text in st.session_state.history:
    st.chat_message(role).write(text)

if task := st.chat_input("Give the agent a task"):
    st.chat_message("user").write(task)
    config = {"configurable": {"thread_id": st.session_state.thread_id},
              "recursion_limit": 25}
    answer = ""
    st.session_state.charts.clear()
    with st.chat_message("assistant"):
        try:
            with st.status("Agent steps", expanded=True):
                for update in st.session_state.agent.stream(
                    {"messages": [{"role": "user", "content": task}]},
                    config, stream_mode="updates",
                ):
                    for data in update.values():
                        for m in (data or {}).get("messages", []):
                            for call in getattr(m, "tool_calls", []):
                                st.write(f"Calling {call['name']}: {call['args']}")
                            if m.type == "ai" and not m.tool_calls:
                                answer = m.text
        except Exception as e:  # show rate limits and tool failures in the page
            answer = f"Something went wrong: {e}"
        st.write(answer)
        for chart in st.session_state.charts:
            st.bar_chart(chart)
    st.session_state.history += [("user", task), ("assistant", answer)]
