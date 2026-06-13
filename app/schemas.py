"""
Pydantic schemas for request/response validation.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class NoteSaveRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Note title (used as filename)")
    content: str = Field(..., min_length=1, description="Markdown content of the note")


class NoteMeta(BaseModel):
    title: str
    filename: str
    size_bytes: int
    created_at: datetime
    modified_at: datetime


class NoteDetail(NoteMeta):
    content: str


class NoteRendered(BaseModel):
    title: str
    filename: str
    html: str


class GrammarIssue(BaseModel):
    message: str
    context: str
    offset: int
    length: int
    replacements: list[str]
    rule_id: str


class GrammarCheckResponse(BaseModel):
    total_issues: int
    issues: list[GrammarIssue]


class HealthResponse(BaseModel):
    status: str
    version: str