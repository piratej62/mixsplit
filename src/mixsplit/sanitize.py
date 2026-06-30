from __future__ import annotations

import os
import re

INVALID_FILENAME_CHARS = set('/\\:*?"<>|')
RESERVED_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def sanitize_filename(value: object, max_length: int = 180) -> str:
    """Return a Windows-safe filename-ish string while preserving unicode."""

    text = "" if value is None else str(value)
    text = "".join(" " if char in INVALID_FILENAME_CHARS else char for char in text)
    text = re.sub(r"\s+", " ", text).strip(" .")
    if not text:
        text = "track"

    text = _avoid_reserved_name(text)
    if len(text) > max_length:
        text = _truncate_preserving_extension(text, max_length)
        text = _avoid_reserved_name(text)
    return text or "track"


def _avoid_reserved_name(name: str) -> str:
    root, ext = os.path.splitext(name)
    if root.upper() in RESERVED_NAMES:
        return f"{root}_{ext}"
    if name.upper() in RESERVED_NAMES:
        return f"{name}_"
    return name


def _truncate_preserving_extension(name: str, max_length: int) -> str:
    if max_length < 1:
        return ""

    root, ext = os.path.splitext(name)
    if len(ext) > 16:
        root, ext = name, ""

    root_limit = max_length - len(ext)
    if root_limit < 1:
        return name[:max_length].strip(" .")

    root = root[:root_limit].rstrip(" .")
    truncated = f"{root}{ext}"
    return truncated[:max_length].strip(" .")
