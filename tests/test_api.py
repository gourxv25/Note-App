"""
Test suite for the Markdown Notes API.
Run with: pytest tests/ -v
"""

import json
from unittest.mock import patch, MagicMock

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.config import NOTES_DIR

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_notes():
    for f in NOTES_DIR.glob("*.md"):
        f.unlink()
    yield
    for f in NOTES_DIR.glob("*.md"):
        f.unlink()


SAMPLE_MD = """# Hello World

This is a **bold** statement and _italic_ text.

## Code Example

```python
def greet(name):
    return f"Hello, {name}!"
```

- Item one
- Item two
"""

FAKE_LT_RESPONSE = {
    "matches": [{
        "message": "Possible agreement error.",
        "offset": 5, "length": 2,
        "context": {"text": "This are a test sentence."},
        "replacements": [{"value": "is"}],
        "rule": {"id": "AGREEMENT_SENT_START"},
    }]
}
FAKE_LT_CLEAN = {"matches": []}


def _mock_lt(payload):
    mock_resp = MagicMock()
    mock_resp.json.return_value = payload
    mock_resp.raise_for_status.return_value = None
    return mock_resp


# health
def test_health():
    assert client.get("/health").json()["status"] == "ok"

# save + list
def test_save_note_returns_201():
    r = client.post("/notes/", json={"title": "My First Note", "content": SAMPLE_MD})
    assert r.status_code == 201
    assert r.json()["filename"] == "my-first-note.md"

def test_list_notes_empty():
    assert client.get("/notes/").json() == []

def test_list_notes_after_save():
    client.post("/notes/", json={"title": "Note A", "content": "# A"})
    client.post("/notes/", json={"title": "Note B", "content": "# B"})
    filenames = [n["filename"] for n in client.get("/notes/").json()]
    assert "note-a.md" in filenames and "note-b.md" in filenames

# get
def test_get_note_content():
    client.post("/notes/", json={"title": "Test Note", "content": SAMPLE_MD})
    assert "Hello World" in client.get("/notes/test-note.md").json()["content"]

def test_get_nonexistent_note_returns_404():
    assert client.get("/notes/does-not-exist.md").status_code == 404

# render
def test_render_note_returns_html():
    client.post("/notes/", json={"title": "Render Me", "content": "# Title\nParagraph."})
    r = client.get("/notes/render-me.md/render")
    assert "<h1" in r.text and "Paragraph" in r.text

def test_render_note_full_page():
    client.post("/notes/", json={"title": "Full Page", "content": "# Hi"})
    r = client.get("/notes/full-page.md/render?full_page=true")
    assert "<!DOCTYPE html>" in r.text and "<style>" in r.text

def test_render_preview_no_save():
    r = client.post("/notes/render-preview",
        json={"title": "Preview", "content": "## Preview\nThis is a **test**."})
    assert "<h2" in r.text and "<strong>" in r.text
    assert client.get("/notes/").json() == []

# upload
def test_upload_md_file():
    r = client.post("/notes/upload",
        files={"file": ("uploaded.md", b"# Uploaded", "text/markdown")})
    assert r.status_code == 201

def test_upload_non_md_rejected():
    assert client.post("/notes/upload",
        files={"file": ("note.txt", b"hello", "text/plain")}).status_code == 422

# delete
def test_delete_note():
    client.post("/notes/", json={"title": "Delete Me", "content": "bye"})
    assert client.delete("/notes/delete-me.md").status_code == 204
    assert client.get("/notes/delete-me.md").status_code == 404

def test_delete_nonexistent_returns_404():
    assert client.delete("/notes/ghost.md").status_code == 404

# grammar
@patch("app.services.grammar_service.requests.post")
def test_grammar_check_returns_structure(mock_post):
    mock_post.return_value = _mock_lt(FAKE_LT_RESPONSE)
    r = client.post("/grammar/check",
        json={"title": "Test", "content": "This are a test sentence."})
    data = r.json()
    assert data["total_issues"] == 1
    assert data["issues"][0]["rule_id"] == "AGREEMENT_SENT_START"

@patch("app.services.grammar_service.requests.post")
def test_grammar_check_clean_text_has_zero_issues(mock_post):
    mock_post.return_value = _mock_lt(FAKE_LT_CLEAN)
    r = client.post("/grammar/check",
        json={"title": "Clean", "content": "The quick brown fox jumps over the lazy dog."})
    assert r.json()["total_issues"] == 0

@patch("app.services.grammar_service.requests.post")
def test_grammar_check_saved_note(mock_post):
    mock_post.return_value = _mock_lt(FAKE_LT_RESPONSE)
    client.post("/notes/", json={"title": "Grammar Note", "content": "She go to store."})
    assert "total_issues" in client.post("/grammar/check/grammar-note.md").json()

def test_grammar_check_missing_note_returns_404():
    assert client.post("/grammar/check/missing.md").status_code == 404

@patch("app.services.grammar_service.requests.post")
def test_grammar_strips_markdown_before_check(mock_post):
    mock_post.return_value = _mock_lt(FAKE_LT_CLEAN)
    client.post("/grammar/check",
        json={"title": "MD", "content": "# Heading\n```python\ncode()\n```\nPlain text."})
    called_text = mock_post.call_args[1]["data"]["text"]
    assert "#" not in called_text and "```" not in called_text