import streamlit as st
import time
import os
import tempfile
from dotenv import load_dotenv
from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarizer import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.rag_engine import build_rag_chain, ask_question

load_dotenv()

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Video Assistant",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",   # sidebar hidden by default
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:ital,wght@0,400;0,500;1,400&family=DM+Sans:wght@300;400;500&display=swap');

:root {
    --bg:       #0d0f14;
    --surface:  #13161e;
    --surface2: #1a1e2a;
    --border:   #252935;
    --accent:   #f0c040;
    --accent2:  #3de0c0;
    --accent3:  #e05050;
    --text:     #e8eaf0;
    --muted:    #7a8099;
    --radius:   12px;
}

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    background-color: var(--bg) !important;
    font-family: 'DM Sans', sans-serif;
    color: var(--text);
}

/* hide sidebar toggle & default chrome */
[data-testid="stSidebar"]          { display: none !important; }
[data-testid="collapsedControl"]   { display: none !important; }
#MainMenu, footer, header          { visibility: hidden; }
[data-testid="stToolbar"]          { display: none; }

/* constrain main content width */
[data-testid="stMainBlockContainer"] {
    max-width: 900px !important;
    margin: 0 auto !important;
    padding: 2rem 1.5rem 4rem !important;
}

/* ── Typography ── */
h1,h2,h3 { font-family:'Syne',sans-serif !important; }
code,pre  { font-family:'DM Mono',monospace !important; }

/* ── Hero ── */
.hero { padding: 2.8rem 0 1.8rem; border-bottom: 1px solid var(--border); margin-bottom: 2.2rem; }
.hero-badge {
    display: inline-block;
    background: rgba(240,192,64,.12);
    color: var(--accent);
    border: 1px solid rgba(240,192,64,.3);
    border-radius: 100px;
    font-family: 'DM Mono', monospace;
    font-size: .7rem; letter-spacing: .13em;
    padding: .28rem .9rem; margin-bottom: 1rem;
    text-transform: uppercase;
}
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.2rem, 5vw, 3.4rem);
    font-weight: 800; line-height: 1.08; margin: 0 0 .55rem;
    background: linear-gradient(135deg,#f0c040 0%,#3de0c0 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.hero-sub { color: var(--muted); font-size: .97rem; font-weight: 300; }

/* ── Input panel ── */
.input-panel {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.6rem;
    margin-bottom: 1.8rem;
}
.input-panel-label {
    font-family: 'DM Mono', monospace;
    font-size: .68rem; letter-spacing: .14em; text-transform: uppercase;
    color: var(--muted); margin-bottom: 1rem;
}

/* ── Cards ── */
.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.5rem; margin-bottom: 1.2rem;
    position: relative; overflow: hidden;
}
.card::before {
    content:''; position:absolute; top:0;left:0;right:0; height:2px;
    background:linear-gradient(90deg,var(--accent),var(--accent2));
    opacity:0; transition:opacity .3s;
}
.card:hover::before { opacity:1; }
.card-label {
    font-family:'DM Mono',monospace; font-size:.7rem; letter-spacing:.14em;
    text-transform:uppercase; color:var(--muted); margin-bottom:.8rem;
}

/* ── Pills ── */
.pill {
    display:inline-block; border-radius:100px; padding:.25rem .85rem;
    font-family:'DM Mono',monospace; font-size:.75rem; font-weight:500; margin-bottom:1rem;
}
.pill-yellow { background:rgba(240,192,64,.15);  color:var(--accent);  border:1px solid rgba(240,192,64,.25); }
.pill-teal   { background:rgba(61,224,192,.12);  color:var(--accent2); border:1px solid rgba(61,224,192,.2);  }
.pill-red    { background:rgba(224,80,80,.12);   color:var(--accent3); border:1px solid rgba(224,80,80,.2);   }

/* ── Bullet lists ── */
.bullet-list { list-style:none; padding:0; margin:0; }
.bullet-list li {
    padding:.55rem 0; border-bottom:1px solid var(--border);
    font-size:.9rem; line-height:1.5; display:flex; gap:.75rem; align-items:flex-start;
}
.bullet-list li:last-child { border-bottom:none; }
.bullet-dot { flex-shrink:0; width:6px;height:6px;border-radius:50%; margin-top:.45rem; }
.dot-yellow { background:var(--accent); }
.dot-teal   { background:var(--accent2); }
.dot-red    { background:var(--accent3); }

/* ── Transcript ── */
.transcript-box {
    background:var(--surface2); border:1px solid var(--border); border-radius:var(--radius);
    padding:1.2rem 1.4rem; font-family:'DM Mono',monospace; font-size:.8rem;
    line-height:1.7; color:#9aa0b8; max-height:300px; overflow-y:auto;
}
.transcript-box::-webkit-scrollbar { width:4px; }
.transcript-box::-webkit-scrollbar-thumb { background:var(--border); border-radius:2px; }

/* ── Chat ── */
.chat-wrap { display:flex; flex-direction:column; gap:.75rem; }
.msg-user, .msg-bot {
    max-width:80%; padding:.8rem 1.1rem; border-radius:var(--radius);
    font-size:.9rem; line-height:1.55;
}
.msg-user { align-self:flex-end; background:rgba(240,192,64,.14); border:1px solid rgba(240,192,64,.25); }
.msg-bot  { align-self:flex-start; background:var(--surface2); border:1px solid var(--border); }
.msg-role { font-family:'DM Mono',monospace; font-size:.65rem; letter-spacing:.1em;
            text-transform:uppercase; margin-bottom:.3rem; opacity:.55; }

/* ── Step progress ── */
.step-row  { display:flex; align-items:center; gap:.75rem; margin:.4rem 0; }
.step-dot  { width:8px;height:8px; border-radius:50%; flex-shrink:0; }
.step-done { background:var(--accent2); }
.step-wait { background:var(--border); }
.step-run  { background:var(--accent); animation:pulse 1s infinite; }
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.35} }
.step-label { font-family:'DM Mono',monospace; font-size:.78rem; color:var(--muted); }
.step-label.done { color:var(--text); }

/* ── Source tag ── */
.source-tag {
    display:inline-block; background:rgba(61,224,192,.1);
    color:var(--accent2); border:1px solid rgba(61,224,192,.2);
    border-radius:6px; font-family:'DM Mono',monospace;
    font-size:.7rem; padding:.2rem .6rem; margin-top:.4rem;
}

/* ── Stats strip ── */
.stats-strip {
    display:flex; gap:1rem; flex-wrap:wrap;
    background:var(--surface); border:1px solid var(--border);
    border-radius:var(--radius); padding:1rem 1.4rem; margin-bottom:1.5rem;
}
.stat-item { display:flex; flex-direction:column; gap:.2rem; }
.stat-val { font-family:'DM Mono',monospace; font-size:1.3rem; font-weight:600; color:var(--accent); }
.stat-key { font-family:'DM Mono',monospace; font-size:.65rem; letter-spacing:.1em; text-transform:uppercase; color:var(--muted); }

/* ── Streamlit widget overrides ── */
.stTextInput > div > div > input,
.stSelectbox > div > div > div {
    background:var(--surface2) !important; border:1px solid var(--border) !important;
    border-radius:8px !important; color:var(--text) !important;
    font-family:'DM Sans',sans-serif !important;
}
.stButton > button {
    background:var(--accent) !important; color:#0d0f14 !important;
    border:none !important; border-radius:8px !important;
    font-family:'Syne',sans-serif !important; font-weight:700 !important;
    font-size:.9rem !important; padding:.55rem 1.6rem !important;
    transition:transform .15s, box-shadow .15s !important;
}
.stButton > button:hover {
    transform:translateY(-1px) !important;
    box-shadow:0 6px 20px rgba(240,192,64,.25) !important;
}
.stRadio > div { gap:.5rem !important; }
.stRadio label { color:var(--text) !important; font-family:'DM Sans',sans-serif !important; font-size:.9rem !important; }
[data-testid="stFileUploader"] {
    background:var(--surface2) !important; border:1px dashed var(--border) !important;
    border-radius:var(--radius) !important;
}
[data-testid="stFileUploader"]:hover { border-color:rgba(240,192,64,.4) !important; }
[data-testid="stTab"] button { font-family:'Syne',sans-serif !important; font-weight:600 !important; color:var(--muted) !important; }
[data-testid="stTab"] button[aria-selected="true"] { color:var(--accent) !important; border-bottom:2px solid var(--accent) !important; }
.stMarkdown p { color:var(--text); }
label { color:var(--muted) !important; font-family:'DM Mono',monospace !important; font-size:.78rem !important; }
.stSpinner > div { border-top-color:var(--accent) !important; }
[data-testid="stSelectbox"] { margin-top:.2rem; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def parse_list(raw: str) -> list[str]:
    lines = []
    for line in raw.splitlines():
        line = line.strip().lstrip("•-*›").strip()
        if line:
            lines.append(line)
    return lines or [raw.strip()]


def card_list(items: list[str], dot_class: str, label: str, pill_class: str):
    items_html = "".join(
        f'<li><span class="bullet-dot {dot_class}"></span><span>{item}</span></li>'
        for item in items
    )
    st.markdown(f"""
    <div class="card">
      <span class="pill {pill_class}">{label}</span>
      <ul class="bullet-list">{items_html}</ul>
    </div>
    """, unsafe_allow_html=True)


def run_pipeline_with_progress(source: str, language: str) -> dict:
    steps = [
        "Processing audio / video",
        "Transcribing speech",
        "Generating title",
        "Summarising content",
        "Extracting action items",
        "Extracting key decisions",
        "Extracting open questions",
        "Building RAG engine",
    ]
    progress_area = st.empty()

    def render_steps(current: int):
        rows = ""
        for i, s in enumerate(steps):
            if i < current:
                rows += f'<div class="step-row"><div class="step-dot step-done"></div><span class="step-label done">✓ {s}</span></div>'
            elif i == current:
                rows += f'<div class="step-row"><div class="step-dot step-run"></div><span class="step-label">{s}…</span></div>'
            else:
                rows += f'<div class="step-row"><div class="step-dot step-wait"></div><span class="step-label">{s}</span></div>'
        progress_area.markdown(f'<div class="card">{rows}</div>', unsafe_allow_html=True)

    render_steps(0); chunks     = process_input(source)
    render_steps(1); transcript = transcribe_all(chunks, language)
    render_steps(2); title      = generate_title(transcript)
    render_steps(3); summary    = summarize(transcript)
    render_steps(4); action_items = extract_action_items(transcript)
    render_steps(5); decisions  = extract_key_decisions(transcript)
    render_steps(6); questions  = extract_questions(transcript)
    render_steps(7); rag_chain  = build_rag_chain(transcript)

    render_steps(len(steps))
    time.sleep(.4)
    progress_area.empty()

    return {
        "title": title, "transcript": transcript, "summary": summary,
        "action_items": action_items, "key_decisions": decisions,
        "open_questions": questions, "rag_chain": rag_chain,
    }


# ── Session state ─────────────────────────────────────────────────────────────
if "result"       not in st.session_state: st.session_state.result = None
if "chat_history" not in st.session_state: st.session_state.chat_history = []


# ══════════════════════════════════════════════════════════════════════════════
# MAIN PAGE
# ══════════════════════════════════════════════════════════════════════════════

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-badge">AI · Transcription · RAG</div>
  <div class="hero-title">Video Intelligence</div>
  <div class="hero-sub">Drop a YouTube link or upload a recording — get a full briefing in seconds.</div>
</div>
""", unsafe_allow_html=True)


# ── Input panel (always visible) ──────────────────────────────────────────────
if not st.session_state.result:
    st.markdown('<div class="input-panel"><div class="input-panel-label">Choose your source</div>', unsafe_allow_html=True)

    input_mode = st.radio(
        "source_type",
        ["🔗 YouTube URL", "📁 Upload File"],
        horizontal=True,
        label_visibility="collapsed",
    )

    source        = None
    uploaded_file = None

    if input_mode == "🔗 YouTube URL":
        source = st.text_input(
            "yt_url", label_visibility="collapsed",
            placeholder="https://youtube.com/watch?v=…",
        )
    else:
        uploaded_file = st.file_uploader(
            "Upload Meeting Recording",
            type=["mp4", "mp3", "wav", "m4a", "webm", "ogg"],
        )
        if uploaded_file:
            st.markdown(
                f'<div class="source-tag">📎 {uploaded_file.name} ({uploaded_file.size // 1024:,} KB)</div>',
                unsafe_allow_html=True,
            )

    col_lang, col_btn = st.columns([2, 1])
    with col_lang:
        language = st.selectbox("Language", ["english", "hinglish"])
    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)   # vertical align
        run_btn = st.button("▶ Analyse", use_container_width=True)

    st.markdown("</div>", unsafe_allow_html=True)

    # ── Run pipeline ──────────────────────────────────────────────────────────
    if run_btn:
        final_source = None

        if input_mode == "🔗 YouTube URL":
            if not source or not source.strip():
                st.warning("Please enter a YouTube URL.")
            else:
                final_source = source.strip()
        else:
            if not uploaded_file:
                st.warning("Please upload a video/audio file.")
            else:
                suffix = os.path.splitext(uploaded_file.name)[-1]
                tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
                tmp.write(uploaded_file.getbuffer())
                tmp.flush(); tmp.close()
                final_source = tmp.name
                st.session_state["_tmp_path"] = tmp.name

        if final_source:
            st.session_state.chat_history = []
            with st.spinner(""):
                try:
                    st.session_state.result = run_pipeline_with_progress(final_source, language)
                except Exception as e:
                    st.error(f"Pipeline failed: {e}")
                finally:
                    if input_mode == "📁 Upload File":
                        _p = st.session_state.pop("_tmp_path", None)
                        if _p and os.path.exists(_p):
                            os.unlink(_p)
            if st.session_state.result:
                st.rerun()

else:
    # ── Reset button ──────────────────────────────────────────────────────────
    if st.button("← New analysis"):
        st.session_state.result = None
        st.session_state.chat_history = []
        st.rerun()


# ── Results ───────────────────────────────────────────────────────────────────
if st.session_state.result:
    r = st.session_state.result

    # Stats strip
    word_count = len(r["transcript"].split())
    ai_count   = len(parse_list(r["action_items"]))
    kd_count   = len(parse_list(r["key_decisions"]))
    oq_count   = len(parse_list(r["open_questions"]))
    st.markdown(f"""
    <div class="stats-strip">
      <div class="stat-item"><div class="stat-val">{word_count:,}</div><div class="stat-key">Words</div></div>
      <div class="stat-item"><div class="stat-val">{ai_count}</div><div class="stat-key">Action Items</div></div>
      <div class="stat-item"><div class="stat-val">{kd_count}</div><div class="stat-key">Decisions</div></div>
      <div class="stat-item"><div class="stat-val">{oq_count}</div><div class="stat-key">Questions</div></div>
    </div>
    """, unsafe_allow_html=True)

    # Title banner
    st.markdown(f"""
    <div class="card" style="border-color:rgba(240,192,64,.3); margin-bottom:1.5rem;">
      <div class="card-label">Detected title</div>
      <div style="font-family:'Syne',sans-serif;font-size:1.5rem;font-weight:700;color:var(--accent);">
        {r['title']}
      </div>
    </div>
    """, unsafe_allow_html=True)

    tab_brief, tab_transcript, tab_chat = st.tabs(["📋 Briefing", "📄 Transcript", "💬 Chat"])

    # ── Briefing ──────────────────────────────────────────────────────────────
    with tab_brief:
        st.markdown('<div class="card"><div class="card-label">Summary</div>', unsafe_allow_html=True)
        st.markdown(f'<p style="font-size:.92rem;line-height:1.7;color:var(--text);margin:0">{r["summary"]}</p>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        with col1: card_list(parse_list(r["action_items"]),  "dot-yellow", "✅ Action Items",   "pill-yellow")
        with col2: card_list(parse_list(r["key_decisions"]), "dot-teal",   "🔑 Key Decisions",  "pill-teal")
        with col3: card_list(parse_list(r["open_questions"]),"dot-red",    "❓ Open Questions",  "pill-red")

    # ── Transcript ────────────────────────────────────────────────────────────
    with tab_transcript:
        st.markdown('<div class="card"><div class="card-label">Full Transcript</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="transcript-box">{r["transcript"]}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        st.download_button("⬇ Download transcript (.txt)", data=r["transcript"],
                           file_name="transcript.txt", mime="text/plain")

    # ── Chat ──────────────────────────────────────────────────────────────────
    with tab_chat:
        st.markdown("""
        <div class="card" style="margin-bottom:1.5rem;">
          <div class="card-label">Chat with your meeting</div>
          <p style="font-size:.85rem;color:var(--muted);margin:0;">
            Ask anything — the RAG engine answers from the transcript.
          </p>
        </div>""", unsafe_allow_html=True)

        if st.session_state.chat_history:
            bubbles = ""
            for msg in st.session_state.chat_history:
                cls   = "msg-user" if msg["role"] == "user" else "msg-bot"
                label = "You"       if msg["role"] == "user" else "Assistant"
                bubbles += f'<div class="{cls}"><div class="msg-role">{label}</div>{msg["text"]}</div>'
            st.markdown(f'<div class="chat-wrap">{bubbles}</div>', unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)

        col_q, col_send = st.columns([5, 1])
        with col_q:
            question = st.text_input("q", placeholder="What was decided about the Q3 roadmap?",
                                     label_visibility="collapsed", key="chat_input")
        with col_send:
            send = st.button("Send", use_container_width=True)

        if send and question.strip():
            st.session_state.chat_history.append({"role": "user", "text": question.strip()})
            with st.spinner("Thinking…"):
                answer = ask_question(r["rag_chain"], question.strip())
            st.session_state.chat_history.append({"role": "bot", "text": answer})
            st.rerun()

elif not st.session_state.result:
    # Empty state
    st.markdown("""
    <div style="text-align:center;padding:4rem 2rem;">
      <div style="font-size:3.2rem;margin-bottom:1rem;">🎬</div>
      <div style="font-family:'Syne',sans-serif;font-size:1.25rem;font-weight:700;color:var(--text);margin-bottom:.5rem;">
        Ready when you are
      </div>
      <div style="color:var(--muted);font-size:.88rem;max-width:340px;margin:0 auto;line-height:1.6;">
        Paste a YouTube URL or upload a local mp4 / mp3 / wav above and hit Analyse.
      </div>
    </div>
    """, unsafe_allow_html=True)