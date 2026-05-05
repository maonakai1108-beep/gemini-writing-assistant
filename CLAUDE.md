# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py

# Run with hot reload (recommended during development)
streamlit run app.py --server.runOnSave true

# Run on a specific port
streamlit run app.py --server.port 8502
```

## Architecture

Single-file Streamlit app (`app.py`) that wraps the Google Gemini API as an AI writing assistant in Japanese.

**Data flow:**
1. Sidebar collects: Gemini API key (or reads from `.env`), model selection, and tool selection
2. `get_model()` initializes `genai.GenerativeModel` with the selected model
3. The selected tool's function renders its UI and calls `generate(model, prompt, temperature)` on submit
4. `generate()` calls `model.generate_content()` and returns the text response

**Tool routing:** `TOOLS` dict maps display labels → tool IDs; `TOOL_FUNCS` dict maps tool IDs → functions. The selected tool function is called at the bottom of the file.

**Adding a new tool:** add an entry to `TOOLS`, implement a `tool_<name>()` function following the existing pattern, and register it in `TOOL_FUNCS`.

## Temperature values per tool

Temperature is intentionally tuned per tool — keep this intent when modifying:

| Tool | Temperature | Reason |
|------|-------------|--------|
| blog | 0.8 | Creative writing |
| sns | 0.9 | High creativity, varied output |
| title | 0.9 | Diverse suggestions |
| email | 0.6 | Balanced |
| tone | 0.5 | Preserves meaning while adjusting style |
| summary | 0.4 | Factual, consistent |
| proofread | 0.3 | Deterministic corrections |
| translate | 0.3 | Accurate, literal |

## Session state keys

| Key | Set by | Used by |
|-----|--------|---------|
| `api_key` | Sidebar text_input | `get_api_key()`, `get_model()` |
| `model_name` | Sidebar selectbox | `get_model()` |

Note: `get_api_key()` is defined but the sidebar reads `os.getenv("GEMINI_API_KEY", "")` directly. `get_api_key()` is only used by `get_model()`.

## UI conventions

Custom CSS is injected once at startup via `st.markdown(..., unsafe_allow_html=True)`. Use these classes for consistency when adding new tools:

- `.tool-desc` — purple-accent description box at top of each tool
- `.output-card` — light grey card wrapping generated output

## Environment

Requires `GEMINI_API_KEY` — either in `.env` (copy from `.env.example`) or entered at runtime in the sidebar. Supported models: `gemini-2.5-flash` (default), `gemini-2.0-flash`, `gemini-1.5-flash`, `gemini-1.5-pro`.
