# Memoir Agent

Turn your raw daily notes (events, thoughts, scientific facts, equations) into
polished, literary, publication-quality chapters.

Works with any OpenAI-compatible API (DeepSeek, Qwen, Kimi, GLM, OpenAI, ...).
You use **your own API key**; nothing is shared with anyone else.

## Roadmap

1. **Step 1 (ready):** notes -> literary chapters
2. **Step 2:** chapters -> book
3. **Step 3:** book -> episodes

## Setup

```bash
git clone <this-repo-url>
cd <repo-folder>
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a file named `.env` in the project folder (see `.env.example`):

```
API_KEY=your_key_here
BASE_URL=https://api.deepseek.com
MODEL=deepseek-chat
```

Never share your `.env` file or your API key.

## Run

```bash
streamlit run app.py
```

Open the page in your browser (usually http://localhost:8501), write your
notes, choose a style in the sidebar, and press **Write chapter**.

Your notes are stored in `data/` and your chapters in `chapters/`. Both stay on
your own computer.

## Other providers

Only the three lines in `.env` change. Example for Alibaba Qwen:

```
API_KEY=your_key_here
BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
MODEL=qwen-plus
```

Model names change over time, so check your provider's docs if you get a
"model not found" error.
