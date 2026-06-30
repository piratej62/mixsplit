from __future__ import annotations

from pathlib import Path

from .models import AlbumMeta, Track


def build_tag_set(track: Track, album_meta: AlbumMeta, total: int) -> dict[str, str]:
    tags = {
        "title": track.title,
        "artist": album_meta.artist,
        "album": album_meta.album,
        "tracknumber": f"{track.index}/{total}",
    }
    if album_meta.year is not None:
        tags["date"] = str(album_meta.year)
    return tags


def apply_tags(path: str | Path, tag_set: dict[str, str]) -> bool:
    """Apply tags with mutagen when a file exists; missing files are a no-op."""

    target = Path(path)
    if not target.exists():
        return False

    try:
        from mutagen import File
        from mutagen.easyid3 import EasyID3
    except ImportError as exc:  # pragma: no cover - optional layer
        raise RuntimeError("Install mixsplit[tag] to apply tags") from exc

    try:
        audio = EasyID3(target)
    except Exception:  # pragma: no cover - optional layer
        audio = File(target, easy=True)
        if audio is None:
            raise ValueError(f"Unsupported audio file: {target}")
        if audio.tags is None:
            audio.add_tags()

    for key, value in tag_set.items():
        audio[key] = str(value)
    audio.save()
    return True
