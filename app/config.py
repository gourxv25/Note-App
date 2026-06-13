"""
Configuration settings for the Markdown Notes API.
"""

import os
from pathlib import Path

# Base directory for storing notes
BASE_DIR = Path(__file__).resolve().parent.parent
NOTES_DIR = BASE_DIR / "notes"
NOTES_DIR.mkdir(exist_ok=True)

# Grammar check settings
GRAMMAR_LANG = os.getenv("GRAMMAR_LANG", "en-US")

# Markdown extensions to enable
MARKDOWN_EXTENSIONS = [
    "fenced_code",
    "tables",
    "toc",
    "nl2br",
    "sane_lists",
    "attr_list",
    "codehilite",
]