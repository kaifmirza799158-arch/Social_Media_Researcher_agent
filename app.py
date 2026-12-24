from __future__ import annotations

import json
import sys
import types
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
NOTEBOOK_FILE = ROOT / "Notebook.ipynb"


@st.cache_resource(show_spinner="Loading the LangGraph team...")
def load_team(notebook_path: str, modified_time: float):
    """Load the notebook's code cells into one reusable module."""
    notebook = json.loads(Path(notebook_path).read_text(encoding="utf-8"))
    module = types.ModuleType("social_media_team")
    module.__file__ = notebook_path
    module.__package__ = ""
    sys.modules["social_media_team"] = module

    for index, cell in enumerate(notebook.get("cells", [])):
        if cell.get("cell_type") != "code":
            continue
        source = "".join(cell.get("source", []))
        # Ignore notebook magics/shell commands if any are added later.
        safe_lines = [
            line for line in source.splitlines()
            if not line.lstrip().startswith(("%", "!"))
        ]
        compiled = compile(
            "\n".join(safe_lines),
            f"Notebook.ipynb[cell {index}]",
            "exec",
        )
        exec(compiled, module.__dict__)

    return module


st.set_page_config(
    page_title="Social Media Post Team",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp { background: #0e1117; }
    .block-container { max-width: 1100px; padding-top: 2rem; }
    .hero {
        padding: 1.35rem 1.5rem;
        border: 1px solid rgba(255,255,255,.12);
        border-radius: 18px;
        background: linear-gradient(120deg, rgba(55,90,150,.25), rgba(30,40,60,.18));
        margin-bottom: 1.2rem;
    }
    .muted { color: #aab4c3; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("✦ Social Media Post Team")
st.caption("A LangGraph workflow for researched, reviewed, platform-ready content.")

if not NOTEBOOK_FILE.exists():
    st.error("Notebook.ipynb was not found beside app.py.")
    st.stop()

team = load_team(str(NOTEBOOK_FILE), NOTEBOOK_FILE.stat().st_mtime)
blueprint = team.TEAM_BLUEPRINT

with st.sidebar:
    st.subheader("Your team")
    st.markdown("**Supervisor** · workflow coordination")
    st.markdown("🔎 **RS — Researcher**")
    st.caption("Web Search · URL Reader")
    st.markdown("✍️ **WR — Writer**")
    st.caption("Creates the post")
    st.markdown("🧐 **RV — Reviewer**")
    st.caption("Reviews and requests revisions")
    st.markdown("✅ **Checker**")
    st.caption("Final factual and safety check")
    st.divider()
    st.caption("Maximum 3 drafts · No automatic publishing")

st.markdown(
    """
    <div class="hero">
      <h3 style="margin:0 0 .35rem 0;">From topic to final post</h3>
      <div class="muted">Research → Write → Review → Check → Final output</div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("post_request"):
    topic = st.text_area(
        "What should the team research and write about?",
        placeholder="Example: How AI tools are helping software developers...",
        height=110,
    )
    c1, c2, c3 = st.columns(3)
    with c1:
        platform = st.selectbox("Platform", ["LinkedIn", "Instagram", "X", "Facebook"])
    with c2:
        audience = st.text_input("Target audience", "Students and technology professionals")
    with c3:
        tone = st.selectbox(
            "Tone",
            ["Professional", "Informative", "Friendly", "Thought-provoking", "Conversational"],
        )
    extra_context = st.text_area(
        "Additional direction (optional)",
        placeholder="Key points, boundaries, or context the team should consider...",
        height=85,
    )
    submitted = st.form_submit_button("Generate post", type="primary", use_container_width=True)

if submitted:
    if not topic.strip():
        st.warning("Enter a topic first.")
        st.stop()

    try:
        with st.spinner("The team is researching, drafting, reviewing, and checking..."):
            result = team.run_post_team(
                topic=topic.strip(),
                platform=platform,
                audience=audience.strip() or "general",
                tone=tone.lower(),
                extra_context=extra_context.strip(),
            )

        st.divider()
        st.subheader("Final result")
        if result.get("approved"):
            st.success(result.get("final_status", "Approved by Checker"))
        else:
            st.warning(result.get("final_status", "Needs human review"))

        st.text_area("Social media post", result.get("post", ""), height=190)
        st.caption(f"Drafts produced: {result.get('drafts', 0)}")

        with st.expander("Team execution steps", expanded=True):
            for index, step in enumerate(result.get("steps", []), start=1):
                st.markdown(f"{index}. {step}")

        with st.expander("Research notes and sources"):
            st.write(result.get("research", "No research notes returned."))
            sources = result.get("sources", [])
            if sources:
                st.markdown("**Sources**")
                for source in sources:
                    st.markdown(f"- {source}")

        with st.expander("Review and final check"):
            st.markdown("**Reviewer feedback**")
            st.write(result.get("reviewer_feedback", ""))
            st.markdown("**Checker verdict**")
            st.write(result.get("checker_feedback", ""))

        if result.get("human_review_required"):
            st.info("Review the flagged content and sources before using or publishing this post.")

    except Exception as exc:
        st.error(f"The workflow could not complete: {type(exc).__name__}: {exc}")
        st.caption("Check your .env credentials, model access, internet connection, and installed dependencies.")

with st.expander("About this workflow"):
    st.write(blueprint["collaboration_pattern"])
    st.write(blueprint["safety_rule"])
    st.write("The application imports the agent workflow directly from Notebook.ipynb. The agents are not duplicated in app.py.")
