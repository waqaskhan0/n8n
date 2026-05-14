# Run with:
# streamlit run e:/my_streamlit/app_1.py

import uuid
import requests
import streamlit as st

# =========================
# Configuration
# =========================
WEBHOOK_URL = "http://localhost:5678/webhook-test/13c126bc-6b42-4414-8836-33773431734f"
REQUEST_TIMEOUT = 60

# =========================
# Page setup
# =========================
st.set_page_config(
    page_title="Instagram AI Assistant",
    page_icon="📸",
    layout="centered"
)

st.title("📸 Instagram AI Assistant")
st.caption("Create Instagram content using your n8n AI Agent workflow")

st.markdown("""
This assistant can help you:
- generate Instagram captions
- create post ideas
- prepare image prompts
- decide whether to publish as image, reel, or story
- use your connected Instagram tools through n8n
""")

# =========================
# Session state
# =========================
if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# =========================
# Helper: parse n8n response
# =========================
def extract_ai_response(response: requests.Response) -> str:
    """
    Safely extract text output from different possible n8n response formats.
    """
    try:
        data = response.json()
    except ValueError:
        return f"Invalid JSON response from webhook:\n\n{response.text}"

    # Common cases
    if isinstance(data, dict):
        if "output" in data:
            return str(data["output"])

        if "text" in data:
            return str(data["text"])

        if "message" in data:
            return str(data["message"])

        if "response" in data:
            return str(data["response"])

        if "data" in data and isinstance(data["data"], list) and data["data"]:
            first = data["data"][0]
            if isinstance(first, dict):
                if "output" in first:
                    return str(first["output"])
                if "text" in first:
                    return str(first["text"])

        # fallback: show JSON as text
        return f"Received JSON response:\n\n{data}"

    if isinstance(data, list) and data:
        first = data[0]
        if isinstance(first, dict):
            if "output" in first:
                return str(first["output"])
            if "text" in first:
                return str(first["text"])
        return str(first)

    return str(data)

# =========================
# Sidebar
# =========================
with st.sidebar:
    st.subheader("Settings")
    st.text_input("Session ID", value=st.session_state.session_id, key="session_id")
    show_debug = st.checkbox("Show debug response", value=False)

    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

# =========================
# Show previous messages
# =========================
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# =========================
# Chat input
# =========================
user_message = st.chat_input("Type your Instagram request...")

if user_message:
    # Show user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    with st.chat_message("user"):
        st.markdown(user_message)

    # Send request to n8n webhook
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.get(
                    WEBHOOK_URL,
                    params={
                        "message": user_message,
                        "sessionId": st.session_state.session_id
                    },
                    timeout=REQUEST_TIMEOUT
                )

                response.raise_for_status()

                if show_debug:
                    st.write("Status code:", response.status_code)
                    try:
                        st.json(response.json())
                    except ValueError:
                        st.text(response.text)

                ai_response = extract_ai_response(response)

            except requests.exceptions.Timeout:
                ai_response = "The request timed out. Please try again."
            except requests.exceptions.RequestException as e:
                ai_response = f"Request failed: {e}"

        st.markdown(ai_response)

    # Save assistant reply
    st.session_state.messages.append({
        "role": "assistant",
        "content": ai_response
    })