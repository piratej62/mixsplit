from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Iterable

from .models import Track

TIMESTAMP_RE = re.compile(
    r"(?<!\d)(?:(?:(\d+):([0-5]?\d):([0-5]\d))|(?:(\d+):([0-5]\d)))(?!\d)"
)
LEADING_MARK_RE = re.compile(
    r"^\s*(?:[-*+\u2022\u2023\u25e6\u2043\u2219]+|\(?\d{1,3}\)?[\.)]|\d{1,3}\s*[-\u2010-\u2015])\s*"
)
SEPARATOR_RE = re.compile(r"^\s*(?:[-\u2010-\u2015\u2212]+|:|\||~)?\s*")


@dataclass(frozen=True)
class _RawTrack:
    title: str
    start_seconds: float
    end_seconds: float | None = None
    order: int = 0


def parse_chapters(chapters: list[dict[str, Any]]) -> list[Track]:
    raw: list[_RawTrack] = []
    for order, chapter in enumerate(chapters):
        if not isinstance(chapter, dict):
            continue
        start = _first_seconds(
            chapter,
            "start_seconds",
            "start",
            "startTime",
            "start_time",
            "time",
            "timestamp",
        )
        if start is None:
            continue
        end = _first_seconds(
            chapter,
            "end_seconds",
            "end",
            "endTime",
            "end_time",
            "stop",
            "stop_time",
        )
        duration = _coerce_seconds(chapter.get("duration"))
        if end is None and duration is not None:
            end = start + duration
        title = _clean_title(
            str(
                chapter.get("title")
                or chapter.get("name")
                or chapter.get("label")
                or ""
            )
        )
        if title:
            raw.append(_RawTrack(title=title, start_seconds=start, end_seconds=end, order=order))
    return _normalize(raw)


def parse_description(text: str, duration: float | int | str | None = None) -> list[Track]:
    raw: list[_RawTrack] = []
    for order, line in enumerate(str(text).splitlines()):
        parsed = _parse_description_line(line, order)
        if parsed is not None:
            raw.append(parsed)
    return _normalize(raw, duration=_coerce_seconds(duration))


def parse_metadata(
    *,
    chapters: list[dict[str, Any]] | None = None,
    description: str | None = None,
    duration: float | int | str | None = None,
) -> list[Track]:
    chapter_tracks = parse_chapters(chapters or []) if chapters else []
    if chapter_tracks:
        return chapter_tracks
    return parse_description(description or "", duration=duration)


def _parse_description_line(line: str, order: int) -> _RawTrack | None:
    cleaned = _strip_leading_marks(line)
    match = TIMESTAMP_RE.search(cleaned)
    if not match:
        return None
    if cleaned[: match.start()].strip():
        return None

    start = _timestamp_match_to_seconds(match)
    title = cleaned[match.end() :]
    title = SEPARATOR_RE.sub("", title)
    title = _clean_title(title)
    if not title:
        return None
    return _RawTrack(title=title, start_seconds=start, order=order)


def _normalize(raw_tracks: Iterable[_RawTrack], duration: float | None = None) -> list[Track]:
    sorted_tracks = sorted(raw_tracks, key=lambda item: (item.start_seconds, item.order))
    deduped: list[_RawTrack] = []
    seen: set[tuple[float, str]] = set()
    seen_starts: set[float] = set()
    for raw in sorted_tracks:
        title = _clean_title(raw.title)
        if not title:
            continue
        start = round(float(raw.start_seconds), 3)
        if start in seen_starts:
            continue
        key = (start, title.casefold())
        if key in seen:
            continue
        seen.add(key)
        seen_starts.add(start)
        deduped.append(
            _RawTrack(
                title=title,
                start_seconds=start,
                end_seconds=None if raw.end_seconds is None else round(float(raw.end_seconds), 3),
                order=raw.order,
            )
        )

    normalized: list[Track] = []
    for index, raw in enumerate(deduped):
        end = raw.end_seconds
        if index + 1 < len(deduped):
            next_start = deduped[index + 1].start_seconds
            if end is None or end > next_start:
                end = next_start
        elif end is None and duration is not None:
            end = round(float(duration), 3)

        if raw.start_seconds < 0:
            continue
        if end is not None and end <= raw.start_seconds:
            continue
        normalized.append(
            Track(
                index=len(normalized) + 1,
                title=raw.title,
                start_seconds=raw.start_seconds,
                end_seconds=end,
            )
        )
    return normalized


def _first_seconds(data: dict[str, Any], *keys: str) -> float | None:
    for key in keys:
        if key in data:
            seconds = _coerce_seconds(data[key])
            if seconds is not None:
                return seconds
    return None


def _coerce_seconds(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return round(float(value), 3)

    text = str(value).strip()
    if not text:
        return None
    match = TIMESTAMP_RE.search(text)
    if match:
        return float(_timestamp_match_to_seconds(match))
    try:
        return round(float(text), 3)
    except ValueError:
        return None


def _timestamp_match_to_seconds(match: re.Match[str]) -> int:
    hours, minutes, seconds, plain_minutes, plain_seconds = match.groups()
    if plain_minutes is not None:
        return int(plain_minutes) * 60 + int(plain_seconds)
    return int(hours) * 3600 + int(minutes) * 60 + int(seconds)


def _strip_leading_marks(text: str) -> str:
    cleaned = text.strip()
    previous = None
    while cleaned and previous != cleaned:
        previous = cleaned
        cleaned = LEADING_MARK_RE.sub("", cleaned).strip()
    return cleaned


def _clean_title(text: str) -> str:
    cleaned = str(text).strip()
    cleaned = _strip_leading_marks(cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip(" -\u2010\u2011\u2012\u2013\u2014\u2015\u2212\t")
