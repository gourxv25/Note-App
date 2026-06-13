"""
Grammar router.

Endpoints
---------
POST /grammar/check            → check grammar of provided markdown text
POST /grammar/check/{filename} → check grammar of a saved note
"""

from fastapi import APIRouter, HTTPException

from app.schemas import GrammarCheckResponse, NoteSaveRequest
from app.services import grammar_service, notes_service

router = APIRouter()


@router.post("/check", response_model=GrammarCheckResponse, summary="Check grammar of Markdown text")
def check_grammar(body: NoteSaveRequest):
    """
    Submit raw Markdown content for grammar checking.
    Markdown syntax is automatically stripped before analysis.
    """
    return grammar_service.check_grammar(body.content)


@router.post(
    "/check/{filename}",
    response_model=GrammarCheckResponse,
    summary="Check grammar of a saved note",
)
def check_saved_note_grammar(filename: str):
    """Grammar-check a note that is already saved on the server."""
    try:
        note = notes_service.get_note(filename)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Note '{filename}' not found.")
    return grammar_service.check_grammar(note.content)