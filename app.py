"""Research Studio: a Streamlit UI for the multi-agent research system.

Keep this file next to pipeline.py and agents.py, then run:
    streamlit run app.py --theme.base dark --theme.primaryColor "#8b89ff"
"""
import re
import time
from datetime import datetime
from html import escape

import streamlit as st
import os

# Load API keys first
os.environ["GOOGLE_API_KEY"] = st.secrets["GOOGLE_API_KEY"]
os.environ["TAVILY_API_KEY"] = st.secrets["TAVILY_API_KEY"]

from agents import (
    build_reader_agent,
    build_search_agent,
    critic_chain,
    writer_chain,
)

st.set_page_config(
    page_title="Research Studio",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------
AGENTS = [
    {
        "key": "search_results",
        "name": "Search agent",
        "job": "Looks for recent and reliable sources on your topic.",
        "color": "#8b89ff",
    },
    {
        "key": "scraped_content",
        "name": "Reader agent",
        "job": "Picks the most relevant link and reads the page.",
        "color": "#0e9f8a",
    },
    {
        "key": "report",
        "name": "Writer",
        "job": "Turns the research into a structured report.",
        "color": "#e8890c",
    },
    {
        "key": "feedback",
        "name": "Critic",
        "job": "Reviews the report and points out weak spots.",
        "color": "#e5484d",
    },
]

EXAMPLES = [
    "Small language models on phones",
    "Green hydrogen in India",
    "How vector databases work",
]

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;700&display=swap');

:root {
    --ink: #f1f3ff;
    --muted: #b4b9da;
    --paper: #0d0f1c;
    --card: #171a2e;
    --line: #2c3152;
    --indigo: #8b89ff;
}

.stApp {
    background: var(--paper);
    color: var(--ink);
    font-family: 'Inter', system-ui, sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1080px;
    padding-top: 2.5rem;
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', system-ui, sans-serif;
    color: var(--ink);
    letter-spacing: -0.02em;
}

section[data-testid="stSidebar"] {
    background: var(--card);
    border-right: 1px solid var(--line);
}

/* Hero with the live agent network */
.hero {
    position: relative;
    height: 300px;
    overflow: hidden;
    border-radius: 24px;
    background: #12152a;
    border: 1px solid var(--line);
}

.hero canvas {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
}

.hero-text {
    position: absolute;
    left: 36px;
    top: 50%;
    transform: translateY(-50%);
    max-width: 46%;
    pointer-events: none;
}

.hero-text h1 {
    margin: 0;
    padding: 0;
    color: #ffffff;
    font-size: clamp(2rem, 4.5vw, 3.4rem);
    line-height: 1.02;
}

.hero-text p {
    margin: 14px 0 0;
    color: #c3c7ee;
    line-height: 1.55;
}

/* Agent cards */
.crew {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin: 12px 0;
}

.agent {
    position: relative;
    background: var(--card);
    border: 1px solid var(--line);
    border-top: 5px solid var(--accent);
    border-radius: 6px 6px 16px 16px;
    padding: 16px;
    min-height: 150px;
}

.agent h4 {
    margin: 0 0 6px;
    padding: 0;
    font-size: 1.05rem;
}

.agent p {
    margin: 0 0 34px;
    color: var(--muted);
    font-size: 0.86rem;
    line-height: 1.5;
}

.state {
    position: absolute;
    left: 16px;
    bottom: 14px;
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--muted);
}

.agent.running {
    border-color: var(--accent);
    box-shadow: 0 0 26px color-mix(in srgb, var(--accent) 45%, transparent);
}

.agent.running .state {
    color: var(--accent);
}

.agent.running::after {
    content: "";
    position: absolute;
    left: 0;
    bottom: 0;
    height: 4px;
    width: 35%;
    background: var(--accent);
    animation: sweep 1.4s ease-in-out infinite;
}

.agent.done {
    background: color-mix(in srgb, var(--accent) 16%, #171a2e);
}

.agent.failed .state {
    color: #ff8589;
}

@keyframes sweep {
    0% { left: 0; }
    50% { left: 65%; }
    100% { left: 0; }
}

/* Activity log */
.log {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 10px 16px;
    font-size: 0.86rem;
}

.log div {
    display: flex;
    gap: 14px;
    padding: 4px 0;
}

.log time {
    color: var(--muted);
    font-variant-numeric: tabular-nums;
}

/* Result figures */
.figures {
    display: flex;
    flex-wrap: wrap;
    gap: 36px;
    padding: 6px 0 14px;
}

.figures b {
    display: block;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.9rem;
    color: var(--indigo);
}

.figures span {
    color: var(--muted);
    font-size: 0.85rem;
}

/* Widgets */
.stApp input {
    background: #0d0f1c;
    color: #f1f3ff;
}

div[data-baseweb="input"], div[data-baseweb="base-input"] {
    background: #0d0f1c;
}

.stApp label, .stApp [data-testid="stMarkdownContainer"] {
    color: #f1f3ff;
}

.stButton button, .stDownloadButton button {
    background: #171a2e;
    border: 1px solid #3a4070;
    color: #f1f3ff;
}

/* Dark lettering on the bright main buttons */
.stApp button[kind="primary"], .stApp button[kind="primaryFormSubmit"] {
    background: #8b89ff;
    border: 0;
}

.stApp button[kind^="primary"] [data-testid="stMarkdownContainer"],
.stApp button[kind^="primary"] p {
    color: #0d0f1c;
    font-weight: 700;
}

div[data-testid="stForm"] {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 16px;
}

.stButton button, .stDownloadButton button, .stFormSubmitButton button {
    border-radius: 10px;
    font-weight: 600;
}

button[data-baseweb="tab"] {
    font-weight: 600;
}

@media (max-width: 800px) {
    .crew { grid-template-columns: repeat(2, 1fr); }
    .hero-text { left: 22px; max-width: 80%; }
    .hero canvas { opacity: 0.35; }
}

@media (prefers-reduced-motion: reduce) {
    .agent.running::after { animation: none; width: 100%; }
}
</style>
"""

# ---------------------------------------------------------------------------
# Hero: canvas network drawn with JavaScript, no image files
# ---------------------------------------------------------------------------
HERO = """
<div class="hero">
    <canvas id="net" aria-hidden="true"></canvas>
    <div class="hero-text">
        <h1>Research Studio</h1>
        <p>Give one topic. Four agents search, read, write and review it.</p>
    </div>
</div>
<script>
(() => {
    const canvas = document.getElementById("net");
    if (!canvas || canvas.dataset.ready) return;
    canvas.dataset.ready = "1";

    const ctx = canvas.getContext("2d");
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const mouse = { x: -999, y: -999 };
    const nodes = [
        { x: 0.58, y: 0.30, color: "#7d7bff", label: "Search" },
        { x: 0.74, y: 0.68, color: "#2fd3ba", label: "Read" },
        { x: 0.84, y: 0.27, color: "#ffab3d", label: "Write" },
        { x: 0.93, y: 0.70, color: "#ff7378", label: "Critique" },
    ];
    const dust = Array.from({ length: 45 }, () => ({
        x: Math.random(),
        y: Math.random(),
        v: 0.0002 + Math.random() * 0.0005,
    }));

    canvas.addEventListener("mousemove", (e) => {
        const box = canvas.getBoundingClientRect();
        mouse.x = e.clientX - box.left;
        mouse.y = e.clientY - box.top;
    });
    canvas.addEventListener("mouseleave", () => {
        mouse.x = mouse.y = -999;
    });

    function circle(x, y, r, color) {
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.arc(x, y, r, 0, Math.PI * 2);
        ctx.fill();
    }

    function frame(time) {
        if (!canvas.isConnected) return;
        const w = (canvas.width = canvas.clientWidth);
        const h = (canvas.height = canvas.clientHeight);

        dust.forEach((d) => {
            if (!still) d.x = (d.x + d.v) % 1;
            circle(d.x * w, d.y * h, 1.4, "rgba(255,255,255,0.25)");
        });

        const points = nodes.map((n, i) => ({
            ...n,
            px: n.x * w,
            py: n.y * h + (still ? 0 : Math.sin(time / 900 + i) * 7),
        }));

        ctx.lineWidth = 2;
        for (let i = 0; i < points.length - 1; i++) {
            const a = points[i];
            const b = points[i + 1];
            ctx.strokeStyle = "rgba(195,199,238,0.35)";
            ctx.beginPath();
            ctx.moveTo(a.px, a.py);
            ctx.lineTo(b.px, b.py);
            ctx.stroke();
            const t = still ? 0.5 : (time / 1600 + i * 0.3) % 1;
            circle(a.px + (b.px - a.px) * t, a.py + (b.py - a.py) * t, 4, a.color);
        }

        points.forEach((p) => {
            const near = Math.hypot(mouse.x - p.px, mouse.y - p.py) < 40;
            circle(p.px, p.py, near ? 26 : 19, p.color + "44");
            circle(p.px, p.py, near ? 14 : 10, p.color);
            ctx.fillStyle = "#ffffff";
            ctx.font = "600 13px Inter, sans-serif";
            ctx.textAlign = "center";
            ctx.fillText(p.label, p.px, p.py + 40);
        });

        requestAnimationFrame(frame);
    }

    requestAnimationFrame(frame);
})();
</script>
"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def to_text(value) -> str:
    """Turn a string, message object or content blocks into plain text."""
    value = getattr(value, "content", value)
    if isinstance(value, list):
        parts = []
        for block in value:
            if isinstance(block, dict):
                parts.append(block.get("text", ""))
            else:
                parts.append(str(block))
        return "\n".join(parts)
    return str(value)


def find_links(text: str) -> list:
    """Collect unique URLs in the order they appear."""
    links = re.findall(r"https?://[^\s\)\]\"'<>]+", text)
    return list(dict.fromkeys(link.rstrip(".,;:") for link in links))


def init_state() -> None:
    defaults = {
        "history": [],
        "current": None,
        "topic_input": "",
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def set_topic(topic: str) -> None:
    st.session_state.topic_input = topic


def open_run(index: int) -> None:
    st.session_state.current = st.session_state.history[index]


def new_research() -> None:
    st.session_state.current = None
    st.session_state.topic_input = ""


def new_run(topic: str) -> dict:
    return {
        "topic": topic,
        "results": {},
        "states": {agent["key"]: "waiting" for agent in AGENTS},
        "times": {},
        "log": [],
        "error": None,
    }


def add_log(run: dict, message: str) -> None:
    run["log"].append((datetime.now().strftime("%H:%M:%S"), message))


# ---------------------------------------------------------------------------
# Pipeline (same logic as pipeline.py, one step at a time)
# ---------------------------------------------------------------------------
def run_search(topic: str) -> str:
    agent = build_search_agent()
    prompt = f"Find recent, reliable and detailed information about : {topic}"
    result = agent.invoke({"messages": [("user", prompt)]})
    return to_text(result["messages"][-1])


def run_reader(topic: str, search_results: str) -> str:
    agent = build_reader_agent()
    prompt = (
        f"Based on the following search results about '{topic}', "
        f"pick the most relevant URL and scrape it for deeper content.\n\n"
        f"Search Results:\n{search_results[:800]}"
    )
    result = agent.invoke({"messages": [("user", prompt)]})
    return to_text(result["messages"][-1])


def run_writer(topic: str, results: dict) -> str:
    research = (
        f"SEARCH RESULTS : \n {results['search_results']} \n\n"
        f"DETAILED SCRAPED CONTENT : \n {results['scraped_content']}"
    )
    return to_text(writer_chain.invoke({"topic": topic, "research": research}))


def run_critic(report: str) -> str:
    return to_text(critic_chain.invoke({"report": report}))


def run_step(key: str, run: dict) -> str:
    topic, results = run["topic"], run["results"]
    if key == "search_results":
        return run_search(topic)
    if key == "scraped_content":
        return run_reader(topic, results["search_results"])
    if key == "report":
        return run_writer(topic, results)
    return run_critic(results["report"])


# ---------------------------------------------------------------------------
# View pieces
# ---------------------------------------------------------------------------
def render_crew(slot, run=None) -> None:
    cards = []
    for agent in AGENTS:
        key = agent["key"]
        state = run["states"][key] if run else "waiting"
        label = {
            "waiting": "Waiting",
            "running": "Working now",
            "done": "Done",
            "failed": "Failed",
        }[state]
        if run and key in run["times"]:
            label += f" in {run['times'][key]:.1f}s"
        cards.append(
            f'<div class="agent {state}" style="--accent:{agent["color"]}">'
            f'<h4>{agent["name"]}</h4>'
            f'<p>{agent["job"]}</p>'
            f'<span class="state">{label}</span>'
            "</div>"
        )
    slot.html(f'<div class="crew">{"".join(cards)}</div>')


def render_log(slot, run: dict) -> None:
    rows = "".join(
        f"<div><time>{stamp}</time><span>{escape(text)}</span></div>"
        for stamp, text in run["log"]
    )
    slot.html(f'<div class="log">{rows}</div>')


def render_figures(run: dict) -> None:
    results = run["results"]
    words = len(results.get("report", "").split())
    links = len(find_links(results.get("search_results", "")))
    seconds = sum(run["times"].values())
    minutes = max(1, round(words / 200)) if words else 0
    figures = [
        (words, "words in the report"),
        (minutes, "minutes to read"),
        (links, "links found"),
        (f"{seconds:.0f}s", "total run time"),
    ]
    body = "".join(
        f"<div><b>{value}</b><span>{label}</span></div>"
        for value, label in figures
    )
    st.html(f'<div class="figures">{body}</div>')


def build_export(run: dict) -> str:
    results = run["results"]
    sections = [f"# {run['topic']}", results.get("report", "")]
    if "feedback" in results:
        sections += ["## Critic's review", results["feedback"]]
    links = find_links(results.get("search_results", ""))
    if links:
        sections += ["## Links found", "\n".join(f"- {link}" for link in links)]
    return "\n\n".join(sections)


def render_results(run: dict) -> None:
    results = run["results"]
    if not results:
        return

    st.subheader(run["topic"])
    render_figures(run)

    tabs = st.tabs(
        ["Report", "Critic's review", "Sources", "Search notes", "Scraped page"]
    )
    missing = "This step did not finish, so there is nothing to show."

    with tabs[0]:
        with st.container(border=True):
            st.markdown(results.get("report", missing))
    with tabs[1]:
        with st.container(border=True):
            st.markdown(results.get("feedback", missing))
    with tabs[2]:
        links = find_links(results.get("search_results", ""))
        if links:
            for link in links:
                st.markdown(f"- <{link}>")
        else:
            st.info("The search notes contain no links.")
    with tabs[3]:
        st.markdown(results.get("search_results", missing))
    with tabs[4]:
        st.markdown(results.get("scraped_content", missing))

    if "report" in results:
        left, right, _ = st.columns([1, 1, 2])
        left.download_button(
            "Download as Markdown",
            build_export(run),
            file_name="research_report.md",
            mime="text/markdown",
            on_click="ignore",
            use_container_width=True,
        )
        right.download_button(
            "Download as text",
            build_export(run),
            file_name="research_report.txt",
            mime="text/plain",
            on_click="ignore",
            use_container_width=True,
        )


def render_sidebar() -> None:
    with st.sidebar:
        st.header("Your research")
        st.button(
            "Start new research",
            on_click=new_research,
            use_container_width=True,
            type="primary",
        )
        history = st.session_state.history
        if not history:
            st.caption("Finished runs appear here until you close the tab.")
        for index in range(len(history) - 1, -1, -1):
            st.button(
                history[index]["topic"][:40],
                key=f"run_{index}",
                on_click=open_run,
                args=(index,),
                use_container_width=True,
            )


def execute(run: dict, crew_slot, log_slot) -> None:
    """Run all four agents, updating the cards and log after each change."""
    progress = st.progress(0.0, text="Starting")
    for number, agent in enumerate(AGENTS, start=1):
        key, name = agent["key"], agent["name"]
        run["states"][key] = "running"
        add_log(run, f"{name} started")
        render_crew(crew_slot, run)
        render_log(log_slot, run)
        progress.progress((number - 1) / len(AGENTS), text=f"{name} is working")

        began = time.perf_counter()
        try:
            output = run_step(key, run)
        except Exception as exc:
            run["states"][key] = "failed"
            run["error"] = (
                f"{name} failed: {exc}. "
                "Check your API keys and usage limits, then run the topic again."
            )
            add_log(run, f"{name} failed")
            break

        run["results"][key] = output
        run["times"][key] = time.perf_counter() - began
        run["states"][key] = "done"
        add_log(run, f"{name} finished with {len(output.split())} words")

    progress.empty()
    render_crew(crew_slot, run)
    render_log(log_slot, run)


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------
def main() -> None:
    init_state()
    st.html(CSS)
    st.html(HERO, unsafe_allow_javascript=True)
    st.write("")

    with st.form("research_form"):
        topic = st.text_input(
            "What do you want to research?",
            key="topic_input",
            placeholder="Type a topic, for example: AI in crop monitoring",
        )
        submitted = st.form_submit_button("Run research", type="primary")

    columns = st.columns(len(EXAMPLES))
    for column, example in zip(columns, EXAMPLES):
        column.button(
            example,
            on_click=set_topic,
            args=(example,),
            use_container_width=True,
        )

    crew_slot = st.empty()
    log_box = st.expander("Activity log", expanded=submitted)
    log_slot = log_box.empty()

    if submitted and topic.strip():
        run = new_run(topic.strip())
        st.session_state.current = run
        st.session_state.history.append(run)
        execute(run, crew_slot, log_slot)
    elif submitted:
        st.warning("Type a topic first, then run the research.")

    render_sidebar()

    run = st.session_state.current
    render_crew(crew_slot, run)
    if run is None:
        log_slot.caption("Nothing has run yet.")
        return
    render_log(log_slot, run)
    if run["error"]:
        st.error(run["error"])
    render_results(run)


main()
