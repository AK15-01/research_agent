import streamlit as st
import os
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

from agents.planner import plan
from agents.researcher import research_all
from agents.summarizer import summarize
from agents.critic import critique, revise
from memory.session_store import new_session
from utils.formatter import markdown_to_pdf_html, clean_report_for_display

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchMind AI",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    background: #fafaf8 !important;
    color: #1c1c1c;
    font-family: 'DM Sans', sans-serif;
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 0; padding-bottom: 2rem; max-width: 1200px; }

/* ── TOP BAR ── */
.rm-topbar {
    background: #1c1c1c;
    color: #fafaf8;
    padding: 14px 32px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: -1rem -1rem 2rem -1rem;
}
.rm-logo {
    font-family: 'Playfair Display', serif;
    font-size: 1.4rem;
    font-weight: 700;
    letter-spacing: 0.5px;
    color: #fafaf8;
}
.rm-logo span { color: #f59e0b; }
.rm-tagline {
    font-size: 0.72rem;
    color: #666;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #e5e5e5;
}
.sidebar-section {
    font-size: 0.65rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 2px;
    color: #999;
    margin: 1.2rem 0 0.5rem 0;
    padding-bottom: 4px;
    border-bottom: 1px solid #f0f0f0;
}
.key-status-ok {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: #f0fdf4;
    color: #16a34a;
    border: 1px solid #bbf7d0;
    border-radius: 4px;
    padding: 3px 8px;
    font-size: 0.65rem;
    font-weight: 600;
}
.key-status-err {
    background: #fff7ed;
    color: #ea580c;
    border-color: #fed7aa;
    display: inline-flex;
    align-items: center;
    gap: 5px;
    border-radius: 4px;
    padding: 3px 8px;
    font-size: 0.65rem;
    font-weight: 600;
}

/* ── SEARCH BAR AREA ── */
.search-label {
    font-family: 'Playfair Display', serif;
    font-size: 1.6rem;
    font-weight: 700;
    color: #1c1c1c;
    margin-bottom: 0.3rem;
}
.search-sub {
    font-size: 0.82rem;
    color: #888;
    margin-bottom: 1.2rem;
}

/* ── PIPELINE STEPS ── */
.pipeline {
    display: flex;
    gap: 0;
    margin: 1.5rem 0;
    border: 1px solid #e5e5e5;
    border-radius: 8px;
    overflow: hidden;
    background: white;
}
.step {
    flex: 1;
    padding: 10px 8px;
    text-align: center;
    font-size: 0.68rem;
    font-weight: 500;
    color: #aaa;
    border-right: 1px solid #f0f0f0;
    transition: all 0.3s;
}
.step:last-child { border-right: none; }
.step.active {
    background: #1c1c1c;
    color: #f59e0b;
    font-weight: 600;
}
.step.done {
    background: #f0fdf4;
    color: #16a34a;
}
.step-icon { font-size: 1rem; display: block; margin-bottom: 2px; }

/* ── CARDS ── */
.card {
    background: white;
    border: 1px solid #e5e5e5;
    border-radius: 8px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 1rem;
}
.card-amber { border-left: 4px solid #f59e0b; }
.card-green { border-left: 4px solid #16a34a; }
.card-blue  { border-left: 4px solid #2563eb; }
.card-red   { border-left: 4px solid #dc2626; }

/* ── SOURCE CHIPS ── */
.source-chip {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 4px;
    padding: 3px 8px;
    font-size: 0.65rem;
    color: #64748b;
    margin: 2px;
    text-decoration: none;
}

/* ── SCORE BADGE ── */
.score-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 44px;
    height: 44px;
    border-radius: 50%;
    font-size: 1.1rem;
    font-weight: 700;
    border: 2px solid;
}
.score-high  { background: #f0fdf4; color: #16a34a; border-color: #16a34a; }
.score-mid   { background: #fffbeb; color: #d97706; border-color: #d97706; }
.score-low   { background: #fff1f2; color: #dc2626; border-color: #dc2626; }

/* ── REPORT AREA ── */
.report-container {
    background: white;
    border: 1px solid #e5e5e5;
    border-radius: 8px;
    padding: 2rem 2.5rem;
    line-height: 1.8;
}
.report-container h1 {
    font-family: 'Playfair Display', serif;
    font-size: 1.8rem;
    border-bottom: 2px solid #1c1c1c;
    padding-bottom: 0.5rem;
    margin-bottom: 1.5rem;
}
.report-container h2 {
    font-family: 'Playfair Display', serif;
    font-size: 1.2rem;
    color: #1c1c1c;
    margin-top: 1.8rem;
    border-left: 3px solid #f59e0b;
    padding-left: 10px;
}

/* ── BUTTONS ── */
.stButton > button {
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
    border-radius: 6px !important;
    transition: all 0.15s !important;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(0,0,0,0.1) !important;
}

/* ── QUERY EXAMPLES ── */
.example-tag {
    display: inline-block;
    background: #f4f4f0;
    border: 1px solid #e0e0dc;
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 0.72rem;
    color: #444;
    margin: 3px;
    cursor: pointer;
}
.example-tag:hover { background: #1c1c1c; color: white; border-color: #1c1c1c; }

/* ── METRIC ROW ── */
.metric-row {
    display: flex;
    gap: 1rem;
    margin: 1rem 0;
}
.metric-box {
    flex: 1;
    background: white;
    border: 1px solid #e5e5e5;
    border-radius: 8px;
    padding: 0.9rem;
    text-align: center;
}
.metric-num {
    font-family: 'Playfair Display', serif;
    font-size: 1.8rem;
    font-weight: 700;
    color: #1c1c1c;
    line-height: 1;
}
.metric-lbl {
    font-size: 0.62rem;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: #999;
    margin-top: 4px;
}

/* ── LOG ── */
.log-line {
    font-size: 0.72rem;
    color: #666;
    padding: 3px 0;
    border-bottom: 1px solid #f5f5f5;
    font-family: 'DM Mono', monospace;
}
.log-line.active { color: #1c1c1c; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

# ─── Top Bar ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="rm-topbar">
  <div>
    <div class="rm-logo">Research<span>Mind</span></div>
    <div class="rm-tagline">Multi-Agent Research System · Powered by DeepSeek + Tavily</div>
  </div>
  <div style="font-size:0.65rem;color:#555;text-align:right;">
    Plan → Search → Synthesize → Critique → Report
  </div>
</div>
""", unsafe_allow_html=True)

# ─── Session State ─────────────────────────────────────────────────────────────
for k, v in {
    "session": None,
    "running": False,
    "log": [],
    "api_keys_set": False,
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-section">API Keys</div>', unsafe_allow_html=True)

    deepseek_key = st.text_input("DeepSeek API Key", type="password",
                                  placeholder="sk-...", key="ds_key")
    tavily_key = st.text_input("Tavily API Key", type="password",
                                placeholder="tvly-...", key="tv_key")

    if deepseek_key:
        os.environ["DEEPSEEK_API_KEY"] = deepseek_key
    if tavily_key:
        os.environ["TAVILY_API_KEY"] = tavily_key

    ds_ok = bool(deepseek_key)
    tv_ok = bool(tavily_key)

    col1, col2 = st.columns(2)
    with col1:
        if ds_ok:
            st.markdown('<div class="key-status-ok">✓ DeepSeek</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="key-status-err">✗ DeepSeek</div>', unsafe_allow_html=True)
    with col2:
        if tv_ok:
            st.markdown('<div class="key-status-ok">✓ Tavily</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="key-status-err">✗ Tavily</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">Get API Keys</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="font-size:0.72rem;color:#666;line-height:1.8;">
    • <a href="https://platform.deepseek.com" target="_blank">platform.deepseek.com</a><br>
    • <a href="https://tavily.com" target="_blank">tavily.com</a> (1000 free/mo)<br><br>
    Tavily not required — falls back to DuckDuckGo
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">Settings</div>', unsafe_allow_html=True)
    auto_revise = st.toggle("Auto-revise if score < 7", value=True)
    show_sources = st.toggle("Show source details", value=True)
    show_subresearch = st.toggle("Show sub-research", value=False)

    st.markdown("---")
    if st.session_state.session:
        sess = st.session_state.session
        st.markdown(f"""
        <div style="font-size:0.7rem;color:#999;line-height:1.8;">
        Last run: {sess.created_at}<br>
        Sources found: {len(sess.all_sources)}<br>
        Quality score: {sess.quality_score}/10
        </div>
        """, unsafe_allow_html=True)

        if st.button("↺ New Research", use_container_width=True):
            st.session_state.session = None
            st.session_state.log = []
            st.rerun()

    st.markdown("---")
    st.markdown("""
    <div style="font-size:0.6rem;color:#bbb;line-height:1.8;">
    ResearchMind v1.0<br>
    github.com/yourname/researchmind
    </div>
    """, unsafe_allow_html=True)


# ─── Main Area ────────────────────────────────────────────────────────────────

if not ds_ok:
    st.markdown("""
    <div class="card card-amber" style="text-align:center;padding:2.5rem;">
        <div style="font-size:1.5rem;margin-bottom:0.5rem;">⬡</div>
        <div style="font-family:'Playfair Display',serif;font-size:1.2rem;margin-bottom:0.5rem;">
            Add your API keys to begin
        </div>
        <div style="font-size:0.8rem;color:#888;">
            DeepSeek key required · Tavily key optional (free tier available)
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ─── Input Area ───────────────────────────────────────────────────────────────
if not st.session_state.session:
    st.markdown('<div class="search-label">What do you want to research?</div>', unsafe_allow_html=True)
    st.markdown('<div class="search-sub">The AI will plan, search, synthesize, and critique a full report automatically.</div>', unsafe_allow_html=True)

    query = st.text_area(
        "",
        placeholder='e.g. "Analyze the competitive landscape of Malaysia e-commerce market"\n     "What are the latest breakthroughs in fusion energy?"\n     "Compare cloud providers for AI workloads in 2024"',
        height=100,
        label_visibility="collapsed",
        key="query_input",
    )

    # Example queries
    st.markdown("""
    <div style="margin:0.5rem 0 1rem 0;">
        <span style="font-size:0.65rem;color:#999;text-transform:uppercase;letter-spacing:1px;">Try these →</span>
    </div>
    """, unsafe_allow_html=True)

    examples = [
        "Malaysia e-commerce competitive landscape 2024",
        "AI agent frameworks comparison LangChain vs AutoGen",
        "Southeast Asia fintech market opportunities",
        "Impact of GenAI on software engineering jobs",
        "Electric vehicle battery technology breakthroughs",
    ]

    example_cols = st.columns(len(examples))
    selected_example = None
    for i, (col, ex) in enumerate(zip(example_cols, examples)):
        with col:
            if st.button(ex, key=f"ex_{i}", use_container_width=True):
                selected_example = ex

    if selected_example:
        query = selected_example

    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        run_btn = st.button("⬡ Start Research", use_container_width=True, type="primary")
    with col_info:
        st.markdown("""
        <div style="font-size:0.72rem;color:#aaa;padding-top:0.6rem;">
        Typically takes 2–4 minutes · Searches 20–30 sources · Generates 1,500–2,500 word report
        </div>
        """, unsafe_allow_html=True)

    if (run_btn or selected_example) and (query or selected_example):
        final_query = query or selected_example
        st.session_state.session = new_session(final_query)
        st.session_state.session.status = "planning"
        st.session_state.log = []
        st.rerun()

    st.stop()


# ─── Research Pipeline ────────────────────────────────────────────────────────
sess = st.session_state.session

def add_log(msg: str):
    ts = datetime.now().strftime("%H:%M:%S")
    st.session_state.log.append(f"{ts}  {msg}")


# Pipeline status bar
steps = ["Plan", "Search", "Synthesize", "Critique", "Done"]
status_map = {
    "planning": 0, "researching": 1,
    "summarizing": 2, "critiquing": 3, "done": 4, "error": 4,
}
current_idx = status_map.get(sess.status, 0)
step_icons = ["🗺", "🔍", "✍", "🔬", "✅"]

steps_html = '<div class="pipeline">'
for i, (s, icon) in enumerate(zip(steps, step_icons)):
    cls = "active" if i == current_idx else ("done" if i < current_idx else "step")
    if sess.status == "done" and i == 4:
        cls = "done"
    steps_html += f'<div class="step {cls}"><span class="step-icon">{icon}</span>{s}</div>'
steps_html += '</div>'

st.markdown(f"**Researching:** {sess.query}")
st.markdown(steps_html, unsafe_allow_html=True)

# ─── Run Pipeline ─────────────────────────────────────────────────────────────
if sess.status not in ("done", "error"):

    progress_placeholder = st.empty()
    log_placeholder = st.empty()

    def update_ui(msg: str):
        add_log(msg)
        progress_placeholder.markdown(f"""
        <div class="card card-amber">
            <div style="font-size:0.65rem;color:#d97706;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">
                In Progress
            </div>
            <div style="font-size:0.9rem;font-weight:500;">{msg}</div>
        </div>
        """, unsafe_allow_html=True)

    try:
        # ── STEP 1: Plan ──────────────────────────────────────────────────────
        if sess.status == "planning":
            update_ui("Planning research structure...")
            research_plan = plan(sess.query)
            sess.research_plan = research_plan.get("report_structure", [])
            sess.sub_questions = research_plan.get("sub_questions", [])
            sess.status = "researching"
            add_log(f"Plan created: {len(sess.sub_questions)} sub-questions, {len(research_plan.get('search_queries', []))} search queries")

        # ── STEP 2: Research ──────────────────────────────────────────────────
        if sess.status == "researching":
            update_ui("Searching the web...")

            def progress_cb(msg):
                update_ui(msg)

            research_plan_dict = {
                "sub_questions": sess.sub_questions,
                "search_queries": [sq for sq in plan(sess.query).get("search_queries", sess.sub_questions)],
            }

            # Re-run planner to get search queries (cached would be better, but simple for now)
            full_plan = plan(sess.query)
            results = research_all(full_plan, sess.query, progress_cb=progress_cb)
            sess.research_results = results

            # Collect all sources
            for r in results:
                sess.all_sources.extend(r.get("sources", []))

            sess.status = "summarizing"
            add_log(f"Research complete: {len(sess.all_sources)} sources found")

        # ── STEP 3: Summarize ─────────────────────────────────────────────────
        if sess.status == "summarizing":
            update_ui("Synthesizing report...")
            full_plan = plan(sess.query)
            draft = summarize(
                query=sess.query,
                research_results=sess.research_results,
                report_structure=full_plan.get("report_structure", sess.research_plan),
                research_angle=full_plan.get("research_angle", ""),
            )
            sess.draft_report = draft
            sess.status = "critiquing"
            add_log("Draft report generated")

        # ── STEP 4: Critique ──────────────────────────────────────────────────
        if sess.status == "critiquing":
            update_ui("Evaluating report quality...")
            critique_result = critique(sess.query, sess.draft_report)
            sess.critique = critique_result.get("critique_summary", "")
            sess.quality_score = critique_result.get("score", 7)
            sess.needs_revision = critique_result.get("needs_revision", False)

            add_log(f"Quality score: {sess.quality_score}/10 — {'Revising...' if sess.needs_revision and auto_revise else 'Accepted'}")

            if sess.needs_revision and auto_revise:
                update_ui(f"Score {sess.quality_score}/10 — Auto-revising report...")
                revised = revise(sess.query, sess.draft_report, critique_result)
                sess.final_report = revised
                add_log("Revision complete")
            else:
                sess.final_report = sess.draft_report

            sess.status = "done"

    except Exception as e:
        sess.status = "error"
        sess.error = str(e)
        add_log(f"ERROR: {e}")

    progress_placeholder.empty()
    st.rerun()


# ─── Results Display ──────────────────────────────────────────────────────────
if sess.status == "error":
    st.markdown(f"""
    <div class="card card-red">
        <strong>Error occurred</strong><br>
        <code style="font-size:0.8rem;">{sess.error}</code><br><br>
        Check your API keys and try again.
    </div>
    """, unsafe_allow_html=True)
    if st.button("↺ Try Again"):
        st.session_state.session = None
        st.rerun()
    st.stop()

if sess.status == "done":
    # ── Metrics row ──
    unique_urls = list({s["url"] for s in sess.all_sources if s.get("url")})
    word_count = len(sess.final_report.split())
    score_cls = "score-high" if sess.quality_score >= 7 else ("score-mid" if sess.quality_score >= 5 else "score-low")

    col_a, col_b, col_c, col_d = st.columns(4)
    with col_a:
        st.markdown(f'<div class="metric-box"><div class="metric-num">{len(sess.sub_questions)}</div><div class="metric-lbl">Sub-questions</div></div>', unsafe_allow_html=True)
    with col_b:
        st.markdown(f'<div class="metric-box"><div class="metric-num">{len(unique_urls)}</div><div class="metric-lbl">Sources</div></div>', unsafe_allow_html=True)
    with col_c:
        st.markdown(f'<div class="metric-box"><div class="metric-num">{word_count:,}</div><div class="metric-lbl">Words</div></div>', unsafe_allow_html=True)
    with col_d:
        st.markdown(f'<div class="metric-box"><div class="metric-num" style="color:{"#16a34a" if sess.quality_score>=7 else "#d97706"}">{sess.quality_score}/10</div><div class="metric-lbl">Quality Score</div></div>', unsafe_allow_html=True)

    st.markdown("")

    # ── Tabs ──
    tab_report, tab_sources, tab_process = st.tabs(["📄 Report", "🔗 Sources", "🔬 Process"])

    with tab_report:
        # Critic note
        if sess.critique:
            st.markdown(f"""
            <div class="card {'card-green' if sess.quality_score >= 7 else 'card-amber'}" style="margin-bottom:1rem;">
                <div style="font-size:0.62rem;text-transform:uppercase;letter-spacing:1px;color:#666;margin-bottom:4px;">
                    Critic Assessment
                </div>
                <div style="font-size:0.82rem;">{sess.critique}</div>
                {'<div style="font-size:0.72rem;color:#16a34a;margin-top:4px;">✓ Auto-revised to improve quality</div>' if sess.needs_revision and auto_revise else ''}
            </div>
            """, unsafe_allow_html=True)

        # Report content
        st.markdown('<div class="report-container">', unsafe_allow_html=True)
        st.markdown(clean_report_for_display(sess.final_report))
        st.markdown('</div>', unsafe_allow_html=True)

        # Export
        st.markdown("---")
        col_dl1, col_dl2, col_space = st.columns([1, 1, 3])
        with col_dl1:
            st.download_button(
                "⬇ Download Markdown",
                data=sess.final_report,
                file_name=f"research_{datetime.now().strftime('%Y%m%d_%H%M')}.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with col_dl2:
            html_report = markdown_to_pdf_html(sess.final_report, sess.query)
            st.download_button(
                "⬇ Download HTML",
                data=html_report,
                file_name=f"research_{datetime.now().strftime('%Y%m%d_%H%M')}.html",
                mime="text/html",
                use_container_width=True,
            )

    with tab_sources:
        unique_sources = []
        seen = set()
        for s in sess.all_sources:
            url = s.get("url", "")
            if url and url not in seen and not s.get("is_direct_answer"):
                seen.add(url)
                unique_sources.append(s)

        st.markdown(f"**{len(unique_sources)} unique sources found**")
        st.markdown("")

        for i, s in enumerate(unique_sources):
            title = s.get("title", s.get("url", "Unknown"))
            url = s.get("url", "")
            score = s.get("score", 0)
            content_preview = s.get("content", "")[:200]

            with st.expander(f"{i+1}. {title[:80]}", expanded=False):
                st.markdown(f"**URL:** [{url}]({url})" if url else "No URL")
                st.markdown(f"**Relevance score:** {score:.2f}")
                st.markdown(f"**Preview:** {content_preview}...")

    with tab_process:
        st.markdown("**Research Plan**")
        for q in sess.sub_questions:
            st.markdown(f"- {q}")

        st.markdown("**Report Structure**")
        for s in sess.research_plan:
            st.markdown(f"- {s}")

        if show_subresearch and sess.research_results:
            st.markdown("---")
            st.markdown("**Sub-research Results**")
            for r in sess.research_results:
                with st.expander(r["question"][:80], expanded=False):
                    st.markdown(r.get("summary", ""))
                    st.markdown("**Key findings:**")
                    for f in r.get("key_findings", []):
                        st.markdown(f"- {f}")

        st.markdown("---")
        st.markdown("**Execution Log**")
        for line in st.session_state.log:
            st.markdown(f'<div class="log-line">{line}</div>', unsafe_allow_html=True)
