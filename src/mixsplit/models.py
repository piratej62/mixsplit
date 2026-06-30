from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Track:
    index: int
    title: str
    start_seconds: float
    end_seconds: float | None = None


@dataclass(frozen=True)
class AlbumMeta:
    album: str
    artist: str
    year: int | str | None = None
    source_url: str | None = None


@dataclass(frozen=True)
class TrackPlan:
    track: Track
    ffmpeg_argv: list[str]
    output_filename: str
    tag_set: dict[str, str]
