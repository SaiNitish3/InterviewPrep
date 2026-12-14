import glob
import html
import os
import random

import requests
import streamlit as st
import yaml

st.set_page_config(page_title="IT Interview Prep", page_icon="🎯", layout="wide")

LEVELS = ["beginner", "intermediate", "advanced"]
BASE_DIR = os.path.dirname(os.path.abspath(__file__))   # folder that contains app.py
LEVEL_ICON = {"beginner": "🟢", "intermediate": "🟡", "advanced": "🔴"}

# display name -> folder under questions/. A role goes live automatically
# once questions/<folder>/ contains at least one .yaml file.
ROLES = {
    "Data Engineering": "data_engineering",
    "Data Analyst": "data_analyst",
    "Full Stack Developer": "full_stack_developer",
    "HTML / Frontend Developer": "html_frontend_developer",
    "Database Developer": "database_developer",
    "Python Developer": "python_developer",
    "Java Developer": "java_developer",
    "Data Scientist": "data_scientist",
    "DevOps Engineer": "devops_engineer",
    "Cloud Engineer": "cloud_engineer",
    "Software Tester (QA)": "software_tester_qa",
}

CSS = """
<style>
.stApp {background-image: linear-gradient(135deg, rgba(99,102,241,.16) 0%, rgba(124,58,237,.10) 50%, rgba(236,72,153,.14) 100%);
        background-attachment: fixed;}
[data-testid="stHeader"] {background: transparent;}
/* ---- dark sidebar with white text ---- */
[data-testid="stSidebar"] {background: linear-gradient(180deg,#1e1b4b 0%,#312e81 55%,#4c1d95 100%);}
[data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span,
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3,
[data-testid="stSidebar"] h4, [data-testid="stSidebar"] li {color: #ffffff;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {color: rgba(255,255,255,.75);}
[data-testid="stSidebar"] hr {border-color: rgba(255,255,255,.25);}
[data-testid="stSidebar"] input, [data-testid="stSidebar"] textarea {
    color: #ffffff !important; background: rgba(255,255,255,.10) !important;}
[data-testid="stSidebar"] input::placeholder {color: rgba(255,255,255,.55) !important;}
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: rgba(255,255,255,.10); border-color: rgba(255,255,255,.25);}
[data-testid="stSidebar"] [data-baseweb="select"] svg {fill: #ffffff;}
[data-testid="stSidebar"] [data-baseweb="select"] div,
[data-testid="stSidebar"] [data-baseweb="select"] span,
[data-testid="stSidebar"] [data-baseweb="select"] input {color: #ffffff !important;}
[data-testid="stSidebar"] [data-baseweb="select"] input::placeholder {color: #ffffff !important; opacity: 1;}
[data-testid="stSidebar"] button {background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.35);}
[data-testid="stSidebar"] button p {color: #ffffff;}
[data-testid="stSidebar"] button svg {fill: #ffffff; color: #ffffff;}
[data-testid="stSidebar"] .b-beginner {color: #166534;}
[data-testid="stSidebar"] .b-intermediate {color: #854d0e;}
[data-testid="stSidebar"] .b-advanced {color: #991b1b;}
.block-container {padding-top: 1.5rem; max-width: 1200px;}
.hero {background: linear-gradient(135deg,#4f46e5 0%,#7c3aed 55%,#ec4899 100%);
       padding: 1.8rem 2.2rem; border-radius: 20px; color: #fff;
       box-shadow: 0 10px 30px rgba(79,70,229,.25);}
.hero h1 {margin: 0 0 .3rem 0; font-size: 2.1rem; color: #fff;}
.hero p {margin: 0; opacity: .92; font-size: 1.05rem; color: #fff;}
.badge {display:inline-block; padding: 2px 12px; border-radius: 999px; font-size: .75rem;
        font-weight: 700; letter-spacing: .02em; text-transform: uppercase;}
.b-beginner {background:#dcfce7; color:#166534;}
.b-intermediate {background:#fef9c3; color:#854d0e;}
.b-advanced {background:#fee2e2; color:#991b1b;}
.chip {display:inline-block; padding: 2px 10px; border-radius: 8px; font-size: .75rem;
       font-weight: 600; background: rgba(124,58,237,.12); color:#7c3aed; margin-left: 6px;}
.qno {float:right; opacity:.55; font-weight:700;}
.pill {display:inline-block; padding: 6px 14px; margin: 4px 6px 4px 0; border-radius: 999px;
       font-size: .85rem; font-weight: 600;}
.pill.live {background:#dcfce7; color:#166534; border:1px solid #86efac;}
.pill.soon {background:#f3f4f6; color:#6b7280; border:1px dashed #d1d5db;}
.maint {border-left: 5px solid #f59e0b; background: rgba(245,158,11,.12);
        padding: .9rem 1.1rem; border-radius: 10px; margin: .5rem 0 1rem 0;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------------- helpers ----------------
def level_for(exp):
    """More than 5 years -> advanced, more than 3 -> intermediate, otherwise beginner."""
    if exp > 5:
        return "advanced"
    if exp > 3:
        return "intermediate"
    return "beginner"


@st.cache_data
def load_bank():
    """Finds question files and groups them by role folder. Returns (bank, warnings).

    Normal layout: questions/<role_folder>/<topic>.yaml, searched from the app folder and the working
    directory, so a project nested inside the repo still works. If nothing is found, falls back to any
    YAML file that looks like a question file and returns a warning so the layout can be fixed.
    """
    roots = {os.path.realpath(BASE_DIR), os.path.realpath(os.getcwd())}
    found, warnings = {}, []
    for root in roots:
        for ext in ("yaml", "yml"):
            pattern = os.path.join(root, "**", "questions", "*", f"*.{ext}")
            for path in glob.glob(pattern, recursive=True):
                found[os.path.realpath(path)] = os.path.basename(os.path.dirname(path))
    if not found:
        for root in roots:
            for ext in ("yaml", "yml"):
                for path in glob.glob(os.path.join(root, "**", f"*.{ext}"), recursive=True):
                    parent = os.path.basename(os.path.dirname(path))
                    found[os.path.realpath(path)] = parent if parent in ROLES.values() else "data_engineering"
        if found:
            warnings.append("Question files were found outside questions/<role>/. "
                            "Please move them to questions/data_engineering/.")

    bank = {}
    for path, slug in sorted(found.items()):
        try:
            with open(path, encoding="utf-8") as f:
                data = yaml.safe_load(f)
        except Exception:
            continue
        if not isinstance(data, dict) or "questions" not in data:
            continue
        for q in data["questions"]:
            q.setdefault("topic", data.get("topic", "General"))
            bank.setdefault(slug, []).append(q)
    return bank, warnings


def badge(level):
    return f"<span class='badge b-{level}'>{LEVEL_ICON[level]} {level}</span>"


def chip(text):
    return f"<span class='chip'>{html.escape(text)}</span>"


def hero(title, subtitle):
    st.markdown(f"<div class='hero'><h1>{title}</h1><p>{subtitle}</p></div>", unsafe_allow_html=True)


def maintenance_box(role):
    st.markdown(
        f"<div class='maint'><b>🚧 {role}</b> is under maintenance. "
        "We're still building this question bank. Please pick another role for now.</div>",
        unsafe_allow_html=True,
    )


TOPIC_LANG = {"SQL": "sql", "Azure Data Factory": "json"}   # default highlighting per topic


def code_lang(q):
    return q.get("lang") or TOPIC_LANG.get(q["topic"], "python")


def show_answer(q):
    st.markdown(q["answer"])
    if q.get("code"):
        st.code(q["code"], language=code_lang(q))


def log_visitor(profile):
    """Save a signup row to Supabase. Silent no-op if secrets are missing or the call fails."""
    try:
        url = st.secrets["supabase"]["url"].rstrip("/")
        key = st.secrets["supabase"]["key"]
    except Exception:
        return
    try:
        requests.post(
            f"{url}/rest/v1/visitors",
            headers={"apikey": key, "Authorization": f"Bearer {key}",
                     "Content-Type": "application/json", "Prefer": "return=minimal"},
            json={"name": profile["name"], "role": profile["role"],
                  "experience_years": profile["exp"], "level": profile["level"]},
            timeout=5,
        )
    except Exception:
        pass


bank, load_warnings = load_bank()
for _w in load_warnings:
    st.warning(_w)
ss = st.session_state
ss.setdefault("profile", None)
ss.setdefault("known", set())
ss.setdefault("reveal", False)
ss.setdefault("quiz_id", None)


# ---------------- landing page (details gate) ----------------
def landing():
    hero(
        "🎯 IT Interview Prep",
        "Real interview questions with answers and working code. "
        "Tell us about yourself and we'll match the right level.",
    )
    st.write("")
    _, center, _ = st.columns([1, 1.6, 1])

    with center:
        with st.container(border=True):
            st.subheader("Get started")
            name = st.text_input("Your name", placeholder="e.g. Sai")
            role = st.selectbox(
                "Role",
                list(ROLES),
                format_func=lambda r: r if ROLES[r] in bank else f"{r}   🚧 under maintenance",
            )
            exp = st.number_input("Years of experience", min_value=0.0, max_value=40.0, value=0.0, step=0.5)
            lvl = level_for(exp)
            st.markdown(f"Your level: {badge(lvl)}", unsafe_allow_html=True)

            available = ROLES[role] in bank
            if not available:
                maintenance_box(role)
            st.caption("By continuing, you agree that we save your name, role and experience to improve this platform.")
            go = st.button("Start practising 🚀", type="primary", disabled=not available, use_container_width=True)
            if go:
                if not name.strip():
                    st.error("Please enter your name to continue.")
                else:
                    ss.profile = {"name": name.strip(), "role": role, "exp": exp, "level": lvl}
                    log_visitor(ss.profile)
                    ss.quiz_id = None
                    st.rerun()

        st.markdown("#### How your level is chosen")
        st.markdown(
            "- 🟢 **Beginner**: up to 3 years of experience\n"
            "- 🟡 **Intermediate**: more than 3 and up to 5 years\n"
            "- 🔴 **Advanced**: more than 5 years"
        )


if not bank:
    st.error("No question files found. Expected questions/<role>/<topic>.yaml next to app.py")
    with st.expander("Debug info", expanded=True):
        st.write("Working directory:", os.getcwd())
        st.write("App folder:", BASE_DIR)
        seen = set()
        for root in {BASE_DIR, os.getcwd()}:
            for dp, dn, fn in os.walk(root):
                dn[:] = [d for d in dn if not d.startswith(".")]
                seen.update(os.path.relpath(os.path.join(dp, f), root) for f in fn)
        st.write("Files visible to the app:", sorted(seen)[:200])
    st.stop()

if ss.profile is None:
    landing()
    st.stop()

# ---------------- practice view ----------------
p = ss.profile
level = p["level"]
pool = bank.get(ROLES[p["role"]], [])

st.sidebar.subheader(f"👋 Hi, {p['name']}")
st.sidebar.caption(f"{p['role']}  ·  {p['exp']:g} yrs experience")
st.sidebar.markdown(badge(level), unsafe_allow_html=True)
if st.sidebar.button("✏️ Change details"):
    ss.profile = None
    ss.quiz_id = None
    st.rerun()

st.sidebar.divider()
st.sidebar.header("Filters")
include_easier = st.sidebar.checkbox("Also include easier levels", value=False)
levels = LEVELS[: LEVELS.index(level) + 1] if include_easier else [level]

topic_counts = {}
for q in pool:
    if q["level"] in levels:
        topic_counts[q["topic"]] = topic_counts.get(q["topic"], 0) + 1
topics = st.sidebar.multiselect(
    "Select topic",
    sorted(topic_counts),
    format_func=lambda t: f"{t} ({topic_counts[t]})",
)
search = st.sidebar.text_input("Search keyword")
hide_known = st.sidebar.checkbox("Hide questions I know")

qs = [
    q
    for q in pool
    if q["level"] in levels
    and q["topic"] in topics
    and (not search or search.lower() in (q["question"] + q["answer"]).lower())
    and not (hide_known and q["id"] in ss.known)
]
known_here = len(ss.known & {q["id"] for q in qs})

if not topics:
    hero(f"Welcome, {html.escape(p['name'])} 👋",
         f"{p['role']} · {LEVEL_ICON[level]} {level.title()} track")
    st.write("")
    st.markdown("#### 👈 Select a topic from the sidebar to see questions")
    st.markdown(
        "".join(f"<span class='pill live'>{html.escape(t)} · {n}</span>"
                for t, n in sorted(topic_counts.items())),
        unsafe_allow_html=True,
    )
    st.stop()

hero(f"Welcome, {html.escape(p['name'])} 👋", f"{p['role']} · {LEVEL_ICON[level]} {level.title()} track")
st.write("")
m1, m2, m3 = st.columns(3)
m1.metric("Questions in view", len(qs))
m2.metric("Marked as known", known_here)
m3.metric("Your level", f"{LEVEL_ICON[level]} {level.title()}")
st.progress(known_here / len(qs) if qs else 0.0, text=f"{known_here} of {len(qs)} known")

tab_study, tab_quiz = st.tabs(["📚 Study", "🧠 Quiz"])

with tab_study:
    if not qs:
        st.info("No questions match your filters. Try 'Also include easier levels' or clear the search.")
    for i, q in enumerate(qs, 1):
        with st.container(border=True):
            st.markdown(f"{badge(q['level'])}{chip(q['topic'])}<span class='qno'>Q{i}</span>", unsafe_allow_html=True)
            st.markdown(f"**{q['question']}**")
            with st.expander("Show answer"):
                show_answer(q)
            known = st.checkbox("I know this", value=q["id"] in ss.known, key=f"k_{q['id']}")
            if known:
                ss.known.add(q["id"])
            else:
                ss.known.discard(q["id"])

with tab_quiz:
    if not qs:
        st.info("No questions match your filters.")
    else:
        if ss.quiz_id not in {q["id"] for q in qs}:
            ss.quiz_id = random.choice(qs)["id"]
            ss.reveal = False
        cur = next(q for q in qs if q["id"] == ss.quiz_id)
        with st.container(border=True):
            st.markdown(f"{badge(cur['level'])}{chip(cur['topic'])}", unsafe_allow_html=True)
            st.subheader(cur["question"])
            c1, c2 = st.columns(2)
            if c1.button("Show answer", use_container_width=True):
                ss.reveal = True
            if c2.button("Next question ➡️", use_container_width=True):
                ss.quiz_id = random.choice(qs)["id"]
                ss.reveal = False
                st.rerun()
            if ss.reveal:
                show_answer(cur)
