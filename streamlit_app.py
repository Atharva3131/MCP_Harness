import os

import requests
import streamlit as st


API_URL = os.getenv("HARNESS_API_URL", "http://localhost:8000").rstrip("/")

st.set_page_config(page_title="Mamenta MCP Tester", page_icon="🧪", layout="wide")
st.title("Mamenta MCP Tester")
st.caption("Sarvam chat model → enabled MCP tools → Mamenta BFF")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        for call in message.get("tool_calls", []):
            with st.expander(f"Tool: {call['name']}"):
                st.json(call)

if prompt := st.chat_input("Ask about a product price or catalog record..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    history = [
        {"role": message["role"], "content": message["content"]}
        for message in st.session_state.messages[:-1]
        if message["role"] in {"user", "assistant"}
    ]

    with st.chat_message("assistant"):
        with st.spinner("Calling Sarvam and MCP..."):
            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    json={"message": prompt, "history": history},
                    timeout=120,
                )
                response.raise_for_status()
                result = response.json()
                st.markdown(result["message"])
                for call in result.get("tool_calls", []):
                    with st.expander(f"Tool: {call['name']}"):
                        st.json(call)
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": result["message"],
                        "tool_calls": result.get("tool_calls", []),
                    }
                )
            except requests.RequestException as exc:
                st.error(f"Harness request failed: {exc}")
