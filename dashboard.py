# dashboard.py
import streamlit as st
import requests
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

# Default API endpoint (adjust if different)
# DEFAULT_API_URL = os.getenv("AI_AGENT_API_URL", "http://127.0.0.1:8000/ask")
DEFAULT_API_URL = os.getenv("AI_AGENT_API_URL", "http://localhost:8000/ask")

st.set_page_config(page_title="AI System Agent Dashboard", layout="wide")

if "history" not in st.session_state:
    st.session_state.history = []
if "logs" not in st.session_state:
    st.session_state.logs = []

def add_log(level, message):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st.session_state.logs.append(f"[{now}] {level}: {message}")

def send_query(message, api_url):
    payload = {"message": message}
    try:
        add_log("INFO", f"Sending to {api_url}: {message}")
        r = requests.post(api_url, json=payload, timeout=60)
        r.raise_for_status()
        data = r.json()
        add_log("SUCCESS", f"Response: {data}")
        return data
    except requests.exceptions.RequestException as e:
        add_log("ERROR", f"{e}")
        return {"error": str(e)}

st.title("AI System Agent — Streamlit Dashboard")
st.markdown(
    "Interact with your AI System Agent (FastAPI `/ask`). Use the prebuilt task buttons or write custom commands."
)

# Sidebar: Settings + quick info
with st.sidebar:
    st.header("Settings")
    api_url = st.text_input("Agent API URL", value=DEFAULT_API_URL)
    st.markdown("**Quick health check**")
    if st.button("Ping API"):
        try:
            resp = requests.get(api_url.replace("/ask", "/"), timeout=8)
            add_log("INFO", f"Ping result code: {resp.status_code}")
            st.success(f"Ping OK — {resp.status_code}")
        except Exception as e:
            add_log("ERROR", f"Ping failed: {e}")
            st.error(f"Ping failed: {e}")

    # st.markdown("---")
    # st.markdown("**Tips**")
    # st.markdown(
    #     "- Make sure FastAPI server is running (`uvicorn main:app --reload`) and reachable.\n"
    #     "- Commands are natural language (e.g. `Create db user alice pass 1234`).\n"
    #     "- For file copy tasks, supply **absolute server paths** (the agent runs on the server)."
    # )
    # st.markdown("---")
    # if st.button("Clear Logs"):
    #     st.session_state.logs = []
    #     st.success("Logs cleared")

# Main UI layout
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Compose Command")
    message_text = st.text_area("Message to agent", height=140, key="message_area")

    # st.markdown("**Quick task templates** (click to fill)")
    # templates = {
    #     "Create DB user": "Create a database user 'test_user' with password 'Test@1234'.",
    #     "Grant DB permission": "Give all privileges on database 'mydb' to user 'test_user'.",
    #     "Copy database": "Copy database 'main_db' to 'backup_db' using user root and password rootpass.",
    #     "Create folder": "Create a folder at /var/www/myapp/data",
    #     "Set folder permission": "Set permissions 0o755 on folder /var/www/myapp/data",
    #     "Copy file": "Copy file from /home/ubuntu/file.txt to /var/www/myapp/data/file.txt"
    # }
    # cols = st.columns(3)
    # i = 0
    # for label, tpl in templates.items():
    #     if cols[i % 3].button(label):
    #         st.session_state.message_area = tpl
    #     i += 1

    st.markdown("**Send**")
    if st.button("Send Command"):
        cmd = st.session_state.get("message_area", "").strip()
        if not cmd:
            st.warning("Please enter a message or use a template.")
        else:
            result = send_query(cmd, api_url)
            entry = {
                "time": datetime.now().isoformat(),
                "cmd": cmd,
                "result": result
            }
            st.session_state.history.insert(0, entry)

    st.markdown("---")
    st.subheader("History")
    if st.session_state.history:
        for h in st.session_state.history[:15]:
            st.markdown(f"**{h['time']}** — `{h['cmd']}`")
            st.json(h["result"])
            st.markdown("---")
    else:
        st.info("No commands sent yet.")

with col2:
    st.subheader("Live Logs")
    if st.session_state.logs:
        # show last 60 logs in reverse chronological
        for line in st.session_state.logs[-60:][::-1]:
            if "ERROR" in line:
                st.markdown(f"<span style='color:#b00020'>{line}</span>", unsafe_allow_html=True)
            elif "SUCCESS" in line:
                st.markdown(f"<span style='color:#0b6b0b'>{line}</span>", unsafe_allow_html=True)
            else:
                st.markdown(line)
    else:
        st.info("No logs yet.")

    # st.markdown("---")
    # st.subheader("Quick Manual Tools")
    # st.markdown("These helpers will craft the command for you (and let you edit it).")
    # db_src = st.text_input("Source DB (for copy)", value="", key="db_src")
    # db_target = st.text_input("Target DB (for copy)", value="", key="db_target")
    # db_user_field = st.text_input("DB Username", value="", key="db_user_field")
    # db_pass_field = st.text_input("DB Password", value="", key="db_pass_field")
    # folder_path = st.text_input("Folder path", value="", key="folder_path")
    # folder_perm = st.text_input("Folder permission (octal, e.g. 0o755)", value="0o755", key="folder_perm")
    # src_file = st.text_input("Source file path", value="", key="src_file")
    # dest_file = st.text_input("Destination file path", value="", key="dest_file")

    # if st.button("Build copy-database command"):
    #     st.session_state.message_area = f"Copy database '{db_src}' to '{db_target}' using user {db_user_field} and password {db_pass_field}."
    # if st.button("Build create-db-user command"):
    #     st.session_state.message_area = f"Create a database user '{db_user_field}' with password '{db_pass_field}'."
    # if st.button("Build grant-permission command"):
    #     st.session_state.message_area = f"Give all privileges on database '{db_target}' to user '{db_user_field}'."
    # if st.button("Build create-folder command"):
    #     st.session_state.message_area = f"Create a folder at {folder_path}"
    # if st.button("Build set-folder-perm command"):
    #     st.session_state.message_area = f"Set permissions {folder_perm} on folder {folder_path}"
    # if st.button("Build copy-file command"):
    #     st.session_state.message_area = f"Copy file from {src_file} to {dest_file}"

st.markdown("---")
st.caption("Dashboard connects to server-side AI Agent. The agent performs the actions on the server — make sure you understand the security implications of allowing remote commands.")
