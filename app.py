from __future__ import annotations

import asyncio
import os

import streamlit as st

from interview_prep.agent import AgentResult, run_agent
from interview_prep.config import MODEL
from interview_prep.documents import documents_ready, extract_text, save_documents

st.set_page_config(page_title="Interview Prep AI", page_icon="✦", layout="wide")
st.markdown(
    """
    <style>
    .stApp { background: #f6f7f2; color: #17221c; }
    [data-testid="stSidebar"] { background: #17221c; }
    [data-testid="stSidebar"] * { color: #f4f3e9 !important; }
    .hero { padding: 2.6rem 2.8rem; border-radius: 24px; background: linear-gradient(120deg,#173f35,#255d4e); color:#fff; margin-bottom:1.5rem; }
    .eyebrow { color:#d7e79e; text-transform:uppercase; letter-spacing:.16em; font-size:.75rem; font-weight:700; }
    .hero h1 { font-size:3.25rem; line-height:1; margin:.45rem 0 .8rem; }
    .hero p { max-width:720px; color:#e5eee9; font-size:1.05rem; }
    .tool-pill { display:inline-block; background:#e7efd2; color:#264333; border-radius:99px; padding:.35rem .7rem; margin:.15rem; font-size:.78rem; }
    div[data-testid="stMetric"] { background:white; border:1px solid #dde2d9; padding:1rem; border-radius:16px; }
    div[data-testid="stMetric"] * { color:#17221c !important; }
    .stButton button { border-radius:999px; font-weight:650; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """<section class="hero"><div class="eyebrow">MCP-powered career intelligence</div>
    <h1>Practice for the role,<br>not the generic interview.</h1>
    <p>Your resume and the job description become live context for an agent that finds gaps,
    builds targeted questions, and coaches every answer.</p></section>""",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Setup")
    st.caption("Your files stay in a local, Git-ignored folder.")
    resume_file = st.file_uploader("Resume", type=["pdf", "docx", "txt", "md"])
    jd_file = st.file_uploader("Job description file", type=["pdf", "docx", "txt", "md"])
    jd_text = st.text_area("Or paste the job description", height=180)
    if st.button("Save interview context", type="primary", use_container_width=True):
        if not resume_file:
            st.error("Upload a resume first.")
        elif not jd_file and not jd_text.strip():
            st.error("Add a job description.")
        else:
            try:
                resume = extract_text(resume_file.name, resume_file.getvalue())
                job = extract_text(jd_file.name, jd_file.getvalue()) if jd_file else jd_text
                save_documents(resume, job)
                st.success("Context saved. The MCP tools are ready.")
            except Exception as exc:
                st.error(str(exc))
    st.divider()
    st.caption(f"Model: `{MODEL}`")
    st.caption("Transport: MCP stdio")

ready = documents_ready()
c1, c2, c3 = st.columns(3)
c1.metric("Context", "Ready" if ready else "Upload files")
c2.metric("MCP tools", "5")
c3.metric("Workflow", "Agentic")

st.markdown(
    """<div style="margin:1.2rem 0">
    <span class="tool-pill">get_resume</span><span class="tool-pill">get_job_description</span>
    <span class="tool-pill">analyze_skill_gaps</span><span class="tool-pill">generate_interview_questions</span>
    <span class="tool-pill">evaluate_answer</span></div>""",
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []

st.subheader("Choose a workflow")
actions = st.columns(3)
prompts = {
    "Analyze my fit": "Analyze my fit for this role. Show matched strengths, priority gaps, and a 3-step preparation plan.",
    "Generate questions": "Generate 6 personalized interview questions: technical, behavioral, and system-design. Explain briefly why each matters.",
    "Build a prep plan": "Create a focused 3-day interview preparation plan based on my resume and this role. Prioritize the highest-impact gaps.",
}
selected = None
for column, (label, prompt) in zip(actions, prompts.items()):
    if column.button(label, use_container_width=True, disabled=not ready):
        selected = prompt

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("traces"):
            with st.expander(f"MCP activity · {len(message['traces'])} tool calls"):
                for trace in message["traces"]:
                    st.code(f"{trace.name}({trace.arguments})\n→ {trace.result_preview}", language="text")

custom = st.chat_input("Ask for coaching, or paste a question and your answer…", disabled=not ready)
user_prompt = selected or custom
if user_prompt:
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    with st.chat_message("user"):
        st.markdown(user_prompt)
    if not os.getenv("OPENAI_API_KEY"):
        st.error("Add OPENAI_API_KEY to a .env file, then restart the app.")
    else:
        with st.chat_message("assistant"):
            with st.spinner("The agent is working through its MCP tools…"):
                try:
                    result: AgentResult = asyncio.run(run_agent(user_prompt))
                    st.markdown(result.text)
                    with st.expander(f"MCP activity · {len(result.traces)} tool calls"):
                        for trace in result.traces:
                            st.code(f"{trace.name}({trace.arguments})\n→ {trace.result_preview}", language="text")
                    st.session_state.messages.append(
                        {"role": "assistant", "content": result.text, "traces": result.traces}
                    )
                except Exception as exc:
                    st.error(f"Agent error: {exc}")
