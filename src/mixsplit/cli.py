from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .models import AlbumMeta
from .parse import parse_metadata
from .plan import plan as build_plan


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mixsplit")
    subparsers = parser.add_subparsers(dest="command", required=True)

    plan_parser = subparsers.add_parser("plan", help="print a split-and-tag plan as JSON")
    plan_parser.add_argument("metadata_json", type=Path)

    args = parser.parse_args(argv)
    if args.command == "plan":
        payload = _load_json(args.metadata_json)
        tracks = parse_metadata(
            chapters=payload.get("chapters"),
            description=payload.get("description"),
            duration=payload.get("duration"),
        )
        album_meta = AlbumMeta(
            album=str(payload.get("album") or ""),
            artist=str(payload.get("artist") or ""),
            year=payload.get("year"),
            source_url=payload.get("source_url"),
        )
        plans = build_plan(tracks, album_meta, ext=str(payload.get("ext") or "mp3"))
        print(json.dumps([_plan_to_json(item) for item in plans], indent=2))
        return 0
    return 2


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    if not isinstance(payload, dict):
        raise ValueError("metadata JSON must contain an object")
    return payload


def _plan_to_json(item: Any) -> dict[str, Any]:
    return {
        "track": asdict(item.track),
        "ffmpeg_argv": item.ffmpeg_argv,
        "output_filename": item.output_filename,
        "tag_set": item.tag_set,
    }


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
