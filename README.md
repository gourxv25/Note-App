# 📝 Markdown Note-taking API

A lightweight RESTful API built with **FastAPI** and **Python** that lets you save, upload, grammar-check, and render Markdown notes as HTML. Designed for developers who want a clean backend for a note-taking application.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Running the Server](#running-the-server)
- [API Reference](#api-reference)
  - [Health](#health)
  - [Notes](#notes)
  - [Grammar](#grammar)
- [Testing the Endpoints](#testing-the-endpoints)
  - [Swagger UI](#swagger-ui)
  - [cURL Examples](#curl-examples)
  - [Automated Tests](#automated-tests)
- [Environment Variables](#environment-variables)
- [Design Decisions](#design-decisions)
- [Contributing](#contributing)

---

## Features

- 📄 **Save notes** by posting Markdown text via JSON
- 📤 **Upload `.md` files** directly via multipart form
- 📋 **List all notes** with metadata (size, timestamps)
- 🔍 **Retrieve raw Markdown** content of any saved note
- 🌐 **Render notes to HTML** — fragment or full styled page
- 👁️ **Live preview** — render Markdown without saving
- 🗑️ **Delete notes** by filename
- ✅ **Grammar check** — checks raw text or any saved note via LanguageTool
- 🩺 **Health check** endpoint for uptime monitoring

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | [FastAPI](https://fastapi.tiangolo.com/) |
| Server | [Uvicorn](https://www.uvicorn.org/) |
| Markdown Rendering | [Python-Markdown](https://python-markdown.github.io/) |
| Grammar Checking | [LanguageTool REST API](https://languagetool.org/http-api/) |
| Validation | [Pydantic v2](https://docs.pydantic.dev/) |
| Testing | [Pytest](https://pytest.org/) + [HTTPX](https://www.python-httpx.org/) |
| Language | Python 3.11+ |

---

## Project Structure

```
markdown-notes/
├── app/
│   ├── __init__.py
│   ├── main.py                  # FastAPI app entry point + CORS middleware
│   ├── config.py                # Central config (paths, language, MD extensions)
│   ├── schemas.py               # Pydantic request/response models
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── health.py            # GET /health
│   │   ├── notes.py             # Notes CRUD, upload, and render endpoints
│   │   └── grammar.py           # Grammar check endpoints
│   └── services/
│       ├── __init__.py
│       ├── notes_service.py     # File I/O, slugify, markdown rendering logic
│       └── grammar_service.py   # Markdown stripping + LanguageTool API calls
├── notes/                       # Persisted .md files (auto-created, git-ignored)
├── tests/
│   ├── __init__.py
│   └── test_api.py              # Full pytest suite (18 tests)
├── requirements.txt
└── README.md
```

---

## Getting Started

### Prerequisites

- Python **3.11** or higher
- `pip` package manager
- Internet access (grammar check calls the LanguageTool public API)

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/your-username/markdown-notes.git
cd markdown-notes
```

**2. Create and activate a virtual environment** (recommended)

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

### Running the Server

```bash
uvicorn app.main:app --reload
```

| URL | Description |
|---|---|
| `http://localhost:8000` | API base URL |
| `http://localhost:8000/docs` | Interactive Swagger UI |
| `http://localhost:8000/redoc` | ReDoc documentation |
| `http://localhost:8000/openapi.json` | Raw OpenAPI schema |

---

## API Reference

### Health

#### `GET /health`

Returns the API status and version.

**Response `200 OK`**
```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

---

### Notes

#### `POST /notes/` — Save a note

Save a note by providing a title and Markdown content. If a note with the same title already exists, it will be overwritten.

**Request body**
```json
{
  "title": "My First Note",
  "content": "# Hello\n\nThis is **bold** and _italic_."
}
```

**Response `201 Created`**
```json
{
  "title": "My First Note",
  "filename": "my-first-note.md",
  "size_bytes": 42,
  "created_at": "2024-06-13T10:00:00",
  "modified_at": "2024-06-13T10:00:00"
}
```

---

#### `POST /notes/upload` — Upload a `.md` file

Upload a Markdown file directly using multipart form data. Maximum file size is **5 MB**.

**Form field:** `file` (must have a `.md` extension)

```bash
curl -X POST http://localhost:8000/notes/upload \
  -F "file=@my-note.md"
```

**Response `201 Created`** — same shape as save note above.

---

#### `GET /notes/` — List all notes

Returns metadata for all saved notes, sorted newest first.

**Response `200 OK`**
```json
[
  {
    "title": "My First Note",
    "filename": "my-first-note.md",
    "size_bytes": 42,
    "created_at": "2024-06-13T10:00:00",
    "modified_at": "2024-06-13T10:00:00"
  }
]
```

---

#### `GET /notes/{filename}` — Get note content

Retrieve the raw Markdown content of a saved note.

**Response `200 OK`**
```json
{
  "title": "My First Note",
  "filename": "my-first-note.md",
  "size_bytes": 42,
  "created_at": "2024-06-13T10:00:00",
  "modified_at": "2024-06-13T10:00:00",
  "content": "# Hello\n\nThis is **bold** and _italic_."
}
```

---

#### `GET /notes/{filename}/render` — Render note to HTML

Returns the HTML rendering of a saved note.

| Query param | Type | Default | Description |
|---|---|---|---|
| `full_page` | boolean | `false` | If `true`, returns a complete HTML page with styling |

**Fragment response** (default) — embeddable HTML snippet:
```html
<h1>Hello</h1>
<p>This is <strong>bold</strong> and <em>italic</em>.</p>
```

**Full page response** (`?full_page=true`) — complete HTML document with GitHub-style CSS.

---

#### `POST /notes/render-preview` — Render preview (no save)

Render Markdown to HTML without saving anything to disk. Useful for live preview in a frontend editor.

**Request body**
```json
{
  "title": "Preview",
  "content": "## Hello\n\nThis is a **preview**."
}
```

**Response `200 OK`** — HTML fragment string.

---

#### `DELETE /notes/{filename}` — Delete a note

Permanently deletes a saved note.

**Response `204 No Content`** on success.
**Response `404 Not Found`** if the note doesn't exist.

---

### Grammar

#### `POST /grammar/check` — Check grammar of text

Submit Markdown content for grammar and spell checking. Markdown syntax is automatically stripped before analysis to avoid false positives on headings, code blocks, and links.

**Request body**
```json
{
  "title": "My Note",
  "content": "She go to the store everyday."
}
```

**Response `200 OK`**
```json
{
  "total_issues": 1,
  "issues": [
    {
      "message": "The verb 'go' does not seem to agree with the subject.",
      "context": "She go to the store everyday.",
      "offset": 4,
      "length": 2,
      "replacements": ["goes"],
      "rule_id": "HE_VERB_AGR"
    }
  ]
}
```

---

#### `POST /grammar/check/{filename}` — Check grammar of a saved note

Grammar-check a note that is already saved on the server by its filename.

**Response** — same shape as above.
**Response `404 Not Found`** if the note doesn't exist.

---

## Testing the Endpoints

### Swagger UI

The easiest way — no extra tools needed. With the server running, open:

```
http://localhost:8000/docs
```

Click any endpoint → **Try it out** → fill in the fields → **Execute**.

---

### cURL Examples

**Save a note**
```bash
curl -X POST http://localhost:8000/notes/ \
  -H "Content-Type: application/json" \
  -d '{"title": "My Note", "content": "# Hello\n\nThis is **markdown**."}'
```

**List notes**
```bash
curl http://localhost:8000/notes/
```

**Get raw content**
```bash
curl http://localhost:8000/notes/my-note.md
```

**Render as full HTML page**
```bash
curl "http://localhost:8000/notes/my-note.md/render?full_page=true"
```

**Upload a file**
```bash
curl -X POST http://localhost:8000/notes/upload \
  -F "file=@/path/to/your/note.md"
```

**Grammar check**
```bash
curl -X POST http://localhost:8000/grammar/check \
  -H "Content-Type: application/json" \
  -d '{"title": "Test", "content": "She go to the store everyday."}'
```

**Delete a note**
```bash
curl -X DELETE http://localhost:8000/notes/my-note.md
```

---

### Automated Tests

The test suite uses `pytest` with a `TestClient` — no running server required.

**Run all 18 tests**
```bash
pytest tests/ -v
```

**Run a single test**
```bash
pytest tests/test_api.py::test_render_note_returns_html -v
```

**Run with output visible**
```bash
pytest tests/ -v -s
```

**Expected output**
```
tests/test_api.py::test_health                              PASSED
tests/test_api.py::test_save_note_returns_201               PASSED
tests/test_api.py::test_list_notes_empty                    PASSED
tests/test_api.py::test_list_notes_after_save               PASSED
tests/test_api.py::test_get_note_content                    PASSED
tests/test_api.py::test_get_nonexistent_note_returns_404    PASSED
tests/test_api.py::test_render_note_returns_html            PASSED
tests/test_api.py::test_render_note_full_page               PASSED
tests/test_api.py::test_render_preview_no_save              PASSED
tests/test_api.py::test_upload_md_file                      PASSED
tests/test_api.py::test_upload_non_md_rejected              PASSED
tests/test_api.py::test_delete_note                         PASSED
tests/test_api.py::test_delete_nonexistent_returns_404      PASSED
tests/test_api.py::test_grammar_check_returns_structure     PASSED
tests/test_api.py::test_grammar_check_clean_text_...        PASSED
tests/test_api.py::test_grammar_check_saved_note            PASSED
tests/test_api.py::test_grammar_check_missing_note_...      PASSED
tests/test_api.py::test_grammar_strips_markdown_before_...  PASSED

18 passed in 0.85s
```

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `GRAMMAR_LANG` | `en-US` | Language code for LanguageTool grammar checks |
| `LANGUAGE_TOOL_URL` | `https://api.languagetool.org/v2/check` | LanguageTool API endpoint — override to use a self-hosted instance |

Example using a self-hosted LanguageTool server:
```bash
export LANGUAGE_TOOL_URL=http://localhost:8081/v2/check
uvicorn app.main:app --reload
```

---

## Design Decisions

**Services layer** — all business logic lives in `app/services/`, completely separate from the route handlers. Routes only parse requests and delegate. This makes unit testing and swapping implementations trivial.

**Grammar via REST API** — uses the [LanguageTool public REST API](https://api.languagetool.org) instead of running a local JVM process. No Java required, works in any environment, and can be pointed at a self-hosted instance via `LANGUAGE_TOOL_URL`.

**Markdown stripping before grammar check** — a regex pipeline removes headings, fenced code blocks, inline code, images, links, bold/italic markers, and list bullets before sending text to LanguageTool. This prevents false positives on Markdown syntax characters.

**Slug-based filenames** — note titles are converted to URL-safe slugs on save (`"My Note"` → `my-note.md`). Deterministic, human-readable, and collision-free within the same title.

**`full_page` query parameter** — the render endpoint returns an HTML fragment by default (easy to embed in a frontend), or a complete styled HTML document when `?full_page=true` is passed.

**5 MB upload cap** — enforced in memory before any disk write, protecting against oversized uploads without needing external middleware.

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make your changes and add tests
4. Ensure all tests pass: `pytest tests/ -v`
5. Open a pull request

---

> Built with [FastAPI](https://fastapi.tiangolo.com/) · Grammar powered by [LanguageTool](https://languagetool.org/)