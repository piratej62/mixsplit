from __future__ import annotations

from .models import AlbumMeta, Track, TrackPlan
from .sanitize import sanitize_filename
from .tag import build_tag_set


def plan(
    tracks: list[Track],
    album_meta: AlbumMeta,
    *,
    ext: str = "mp3",
    input_placeholder: str = "<INPUT>",
    output_placeholder: str = "<OUT>",
) -> list[TrackPlan]:
    _validate_tracks(tracks)
    total = len(tracks)
    width = max(2, len(str(total)))
    clean_ext = _clean_extension(ext)

    planned: list[TrackPlan] = []
    for track in tracks:
        filename = sanitize_filename(
            f"{track.index:0{width}d} - {sanitize_filename(track.title)}.{clean_ext}"
        )
        argv = [
            "ffmpeg",
            "-y",
            "-i",
            input_placeholder,
            "-ss",
            f"{track.start_seconds:.3f}",
        ]
        if track.end_seconds is not None:
            argv.extend(["-to", f"{track.end_seconds:.3f}"])
        argv.extend(["-c", "copy", output_placeholder])
        planned.append(
            TrackPlan(
                track=track,
                ffmpeg_argv=argv,
                output_filename=filename,
                tag_set=build_tag_set(track, album_meta, total),
            )
        )
    return planned


def _validate_tracks(tracks: list[Track]) -> None:
    previous_end: float | None = None
    previous_start: float | None = None

    for position, track in enumerate(tracks):
        if track.start_seconds < 0:
            raise ValueError(f"track {track.index} starts before zero")
        if previous_start is not None and track.start_seconds < previous_start:
            raise ValueError("tracks must be sorted by start time")
        if track.end_seconds is not None and track.end_seconds <= track.start_seconds:
            raise ValueError(f"track {track.index} end must be greater than start")
        if track.end_seconds is None and position != len(tracks) - 1:
            raise ValueError("only the final track may omit end_seconds")
        if previous_end is not None and track.start_seconds < previous_end:
            raise ValueError(f"track {track.index} overlaps the previous track")

        previous_start = track.start_seconds
        previous_end = track.end_seconds


def _clean_extension(ext: str) -> str:
    cleaned = sanitize_filename(str(ext).lstrip(".").strip())
    if not cleaned or cleaned == "track":
        return "mp3"
    return cleaned
