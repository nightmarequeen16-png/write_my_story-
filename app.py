"""
Memoir Agent - simple web interface (Step 1)
Run with:  streamlit run app.py
Uses memoir_agent2.py (any OpenAI-compatible provider).
"""
import streamlit as st

import memoir_agent as m

st.set_page_config(page_title="Memoir Agent", page_icon="📖")
st.title("📖 Memoir Agent")

# ---------- Sidebar: literary style settings ----------
st.sidebar.header("Chapter style")
pov = st.sidebar.selectbox("Point of view", ["first person", "third person"])
tone = st.sidebar.selectbox(
    "Tone",
    [
        "reflective and literary",
        "dramatic and suspenseful",
        "poetic and lyrical",
        "warm and intimate",
        "wondering and scientific",
    ],
)
words = st.sidebar.slider("Target length (words)", 500, 3000, 1500, step=250)
extra = st.sidebar.text_area(
    "Extra instructions (optional)",
    placeholder="e.g. open with a scene at night; keep the equations central",
)

# ---------- 1. Add notes ----------
st.header("1. Add your notes")
text = st.text_area(
    "Events, thoughts, scientific facts, equations...", height=160
)
if st.button("Save notes"):
    if text.strip():
        m.add_entry(text.strip())
        st.success("Saved.")
    else:
        st.warning("Write something first.")

# ---------- 2. Pending notes ----------
entries = m.load_entries()
pending = [e for e in entries if e["chapter"] is None]
st.header(f"2. Waiting notes ({len(pending)})")
for e in pending:
    st.write(f"**{e['date']}** - {e['text']}")

# ---------- 3. Write a chapter ----------
st.header("3. Turn them into a chapter")
title = st.text_input("Chapter title", value="The Beginning")
if st.button("Write chapter"):
    if not pending:
        st.warning("No waiting notes. Add some first.")
    else:
        with st.spinner("Writing your chapter..."):
            m.make_chapter(title, pov=pov, tone=tone, words=words, extra=extra)
        entries = m.load_entries()
        chapter_no = max(e["chapter"] or 0 for e in entries)
        path = m.CHAPTERS_DIR / f"chapter_{chapter_no}.md"
        st.success(f"Chapter {chapter_no} saved to {path}")
        st.markdown(path.read_text(encoding="utf-8"))

# ---------- 4. Previous chapters ----------
if m.CHAPTERS_DIR.exists():
    files = sorted(m.CHAPTERS_DIR.glob("chapter_*.md"))
    if files:
        st.header("Your chapters")
        for f in files:
            with st.expander(f.stem.replace("_", " ").title()):
                st.markdown(f.read_text(encoding="utf-8"))
