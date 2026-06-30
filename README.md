# mixsplit

`mixsplit` turns music mix metadata into a pure split-and-tag plan. It accepts
native chapter dictionaries or a timestamped text description, normalizes the
tracks, and emits:

- an `ffmpeg` argument vector for each split
- a safe output filename
- an ID3-style tag dictionary

The default workflow is dry-run planning only. The library does not call
`ffmpeg`, read audio, or touch the network.

## Install for development

```powershell
python -m pip install -e .[dev]
python -m pytest -q
```

## CLI

```powershell
mixsplit plan metadata.json
```

`metadata.json`:

```json
{
  "description": "00:00 Intro\n03:15 First tune\n08:40 Closer",
  "duration": 720,
  "album": "Sunday Mix",
  "artist": "DJ Example",
  "year": 2026,
  "source_url": "https://example.test/mix",
  "ext": "mp3"
}
```

Output is JSON containing `output_filename`, `ffmpeg_argv`, `tag_set`, and the
normalized `track` for each planned split.

## Python

```python
from mixsplit import AlbumMeta, parse_description, plan

tracks = parse_description("00:00 Intro\n04:30 Song", duration=600)
meta = AlbumMeta(album="Example Mix", artist="DJ Example", year=2026)
plans = plan(tracks, meta, ext="mp3")
```
