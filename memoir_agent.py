"""
Memoir Agent 2 - Step 1 (works with any OpenAI-compatible API:
DeepSeek, Qwen, Kimi, GLM, ...)
Stores raw notes (events, thoughts, science, equations), then turns them
into a polished, literary, publication-quality chapter.

Usage:
    python memoir_agent2.py add "Today I went to university and..."
    python memoir_agent2.py list
    python memoir_agent2.py chapter "Chapter title"
"""
import json
import os
import sys
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # reads API_KEY, BASE_URL, MODEL (and optional MAX_TOKENS) from .env

DATA_FILE = Path("data/entries.json")
CHAPTERS_DIR = Path("chapters")

SYSTEM_PROMPT = """You are an award-winning literary author and editor.
The user gives you raw notes from their life (events, thoughts, scientific facts, equations).
You turn them into one polished, publication-quality chapter of a literary memoir.

FAITHFULNESS
- Preserve every event, fact, number, name and equation from the notes accurately.
- Never invent new events, people, places or factual claims. Never change what an equation means.

CRAFT
- Expand the raw notes into rich, detailed prose: scene-setting, sensory detail, inner thoughts, metaphor, rhythm, smooth transitions.
- You may deepen atmosphere and emotion, but only as plausible interpretation of what the notes give you, never as new facts.
- Avoid cliches, bullet points, lists and sub-headings. Write flowing literary prose with scene breaks where needed.
- Give the chapter a strong opening, a shape (beginning, middle, end) and an ending that resonates.

SCIENTIFIC CONTENT
- Weave scientific facts and equations into the narrative so a general reader understands them: explain what they mean through the narrator's experience, wonder, and analogy.
- When an equation is central, show it on its own line using LaTeX between $$ and $$, then explain it in plain words.

OUTPUT
- Write in clear, natural, elegant English.
- Output only the chapter in Markdown, starting with the chapter title as a # heading."""


def load_entries():
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    return []


def save_entries(entries):
    DATA_FILE.parent.mkdir(exist_ok=True)
    DATA_FILE.write_text(
        json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def add_entry(text):
    entries = load_entries()
    entries.append({"date": str(date.today()), "text": text, "chapter": None})
    save_entries(entries)
    pending = sum(1 for e in entries if e["chapter"] is None)
    print(f"Saved. You have {pending} event(s) waiting for a chapter.")


def list_entries():
    for i, e in enumerate(load_entries(), 1):
        status = f"chapter {e['chapter']}" if e["chapter"] else "pending"
        print(f"{i}. [{e['date']}] ({status}) {e['text']}")


def make_chapter(
    title,
    pov="first person",
    tone="reflective and literary",
    words=1500,
    extra="",
):
    entries = load_entries()
    pending = [e for e in entries if e["chapter"] is None]
    if not pending:
        print("No new events. Use 'add' first.")
        return

    chapter_no = max([e["chapter"] or 0 for e in entries]) + 1
    notes = "\n".join(f"- ({e['date']}) {e['text']}" for e in pending)

    request = (
        f"Chapter title: {title}\n"
        f"Point of view: {pov}\n"
        f"Tone: {tone}\n"
        f"Target length: about {words} words\n"
    )
    if extra.strip():
        request += f"Extra instructions: {extra.strip()}\n"
    request += f"\nRaw notes:\n{notes}\n\nWrite the chapter."

    client = OpenAI(
        api_key=os.environ["API_KEY"],
        base_url=os.environ["BASE_URL"],
    )
    response = client.chat.completions.create(
        model=os.environ["MODEL"],
        max_tokens=int(os.getenv("MAX_TOKENS", "4096")),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": request},
        ],
    )
    chapter_text = response.choices[0].message.content

    CHAPTERS_DIR.mkdir(exist_ok=True)
    path = CHAPTERS_DIR / f"chapter_{chapter_no}.md"
    path.write_text(chapter_text, encoding="utf-8")

    for e in pending:
        e["chapter"] = chapter_no
    save_entries(entries)
    print(f"Chapter written and saved to {path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
    elif sys.argv[1] == "add" and len(sys.argv) > 2:
        add_entry(" ".join(sys.argv[2:]))
    elif sys.argv[1] == "list":
        list_entries()
    elif sys.argv[1] == "chapter" and len(sys.argv) > 2:
        make_chapter(" ".join(sys.argv[2:]))
    else:
        print(__doc__)
