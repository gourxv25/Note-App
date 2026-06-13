"""
Notes router — all note-related endpoints.

Endpoints
---------
GET    /notes/               → list all notes
POST   /notes/               → save note from JSON body
POST   /notes/upload         → upload a .md file
GET    /notes/{filename}     → get note content
GET    /notes/{filename}/render → render note to HTML
DELETE /notes/{filename}     → delete a note
POST   /notes/render-preview → render arbitrary markdown (no save)
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, status
from fastapi.responses import HTMLResponse

from app.schemas import NoteMeta, NoteDetail, NoteRendered, NoteSaveRequest
from app.services import notes_service

router = APIRouter()

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB


@router.get("/", response_model=list[NoteMeta], summary="List all notes")
def list_notes():
    """Return metadata for all saved notes, newest first."""
    return notes_service.list_notes()


@router.post(
    "/",
    response_model=NoteMeta,
    status_code=status.HTTP_201_CREATED,
    summary="Save a note from Markdown text",
)
def save_note(body: NoteSaveRequest):
    """
    Save a note by passing title and markdown content in the request body.
    If a note with the same title already exists it will be overwritten.
    """
    try:
        return notes_service.save_note(title=body.title, content=body.content)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post(
    "/upload",
    response_model=NoteMeta,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a Markdown (.md) file",
)
async def upload_note(file: UploadFile = File(...)):
    """Upload a `.md` file directly. Content-Type should be `text/markdown`."""
    if not file.filename or not file.filename.endswith(".md"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Only .md files are accepted.",
        )
    raw = await file.read()
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds {MAX_UPLOAD_BYTES // 1024 // 1024} MB limit.",
        )
    try:
        return notes_service.save_uploaded_note(filename=file.filename, content=raw)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/{filename}", response_model=NoteDetail, summary="Get note content")
def get_note(filename: str):
    """Retrieve the raw markdown content of a saved note."""
    try:
        return notes_service.get_note(filename)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Note '{filename}' not found.")


@router.get(
    "/{filename}/render",
    summary="Render note to HTML",
    response_class=HTMLResponse,
)
def render_note(filename: str, full_page: bool = False):
    """
    Return the HTML rendering of a saved note.

    - `full_page=false` (default): returns an HTML fragment (just the body content).
    - `full_page=true`: returns a complete HTML page with basic styling.
    """
    try:
        rendered = notes_service.render_note(filename)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Note '{filename}' not found.")

    if full_page:
        html = _wrap_html(rendered.title, rendered.html)
    else:
        html = rendered.html

    return HTMLResponse(content=html)


@router.post(
    "/render-preview",
    summary="Render arbitrary Markdown text to HTML (no save)",
    response_class=HTMLResponse,
)
def render_preview(body: NoteSaveRequest):
    """Convert markdown text to HTML without saving it."""
    html = notes_service.render_markdown_text(body.content)
    return HTMLResponse(content=html)


@router.delete(
    "/{filename}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a note",
)
def delete_note(filename: str):
    """Permanently delete a saved note."""
    try:
        notes_service.delete_note(filename)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Note '{filename}' not found.")


# ── Helpers ──────────────────────────────────────────────────────────────────

def _wrap_html(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            max-width: 800px; margin: 40px auto; padding: 0 20px; line-height: 1.7;
            color: #24292e; }}
    pre  {{ background:#f6f8fa; padding:16px; border-radius:6px; overflow:auto; }}
    code {{ background:#f6f8fa; padding:2px 5px; border-radius:3px; font-size:.9em; }}
    blockquote {{ border-left:4px solid #dfe2e5; margin:0; padding-left:1em; color:#6a737d; }}
    table {{ border-collapse:collapse; width:100%; }}
    th,td {{ border:1px solid #dfe2e5; padding:8px 12px; }}
    th {{ background:#f6f8fa; }}
  </style>
</head>
<body>
{body}
</body>
</html>"""