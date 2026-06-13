"""
Notes service: handles file I/O, markdown rendering, and note metadata
"""

import re
from datetime import datetime
from pathlib import Path

from markdown import markdown

from app.config import NOTES_DIR, MARKDOWN_EXTENSIONS
from app.schemas import NoteMeta, NoteDetail, NoteRendered

def _slugify(title: str) -> str:
    """Convert a title to a slug for filename"""
    slug = title.lower().strip()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_-]+", "-", slug)
    slug = re.sub(r"^-+|-+$", "", slug)
    return slug or "note"

def _note_path(filename: str) -> Path:
    return NOTES_DIR / filename

def _build_meta(path: Path) -> NoteMeta:
    stat = path.stat()
    return NoteMeta(
        title=path.stem.replace("-", " ").title(),
        filename=path.name,
        size_bytes=stat.st_size,
        created_at=datetime.fromtimestamp(stat.st_ctime),
        modified_at=datetime.fromtimestamp(stat.st_mtime)
    )

def _render_markdown(content: str) -> str:
    """Convert markdown text to HTML"""
    return markdown(content, extensions=MARKDOWN_EXTENSIONS)


#----- Public API ------------------------------------------------------------------

def save_note(title: str, content: str) -> NoteMeta:
    """Persist a note to disk. Overwrites if the same title already exists."""
    slug = _slugify(title)
    filename = f"{slug}.md"
    path = _note_path(filename)
    path.write_text(content, encoding="utf-8")
    return _build_meta(path)

def save_uploaded_note(filename: str, content: bytes) -> NoteMeta:
    """Save a raw uploaded .md file."""
    if not filename.endswith(".md"):
        filename = filename + ".md"
    safe_name = re.sub(r"[^\w\-.]", "_", filename)
    path = _note_path(safe_name)
    path.write_bytes(content)
    return _build_meta(path)

def list_notes() -> list[NoteMeta]:
    """Return metadata for all saved notes, sorted by modification time."""
    path = sorted(NOTES_DIR.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    return [_build_meta(p) for p in path]

def get_note(filename: str) -> NoteDetail:
    """Return the content and metadata of a note."""
    path = _note_path(filename)
    if not path.exists():
        raise FileNotFoundError(f"Note '{filename}' not found.")
    content = path.read_text(encoding="utf-8")
    meta = _build_meta(path)
    return NoteDetail(**meta.model_dump(), content=content)


def render_markdown_text(content: str) -> str:
    """Render arbitrary markdown text to HTML (no file I/O)."""
    return _render_markdown(content)


def delete_note(filename: str) -> None:
    """Delete a note file."""
    path = _note_path(filename)
    if not path.exists():
        raise FileNotFoundError(filename)
    path.unlink()

def render_note(filename: str) -> NoteRendered:
    """Load a note and return rendered HTML."""
    note = get_note(filename)

    return NoteRendered(
        title=note.title,
        filename=note.filename,
        html=_render_markdown(note.content)
    )