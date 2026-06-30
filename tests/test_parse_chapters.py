from mixsplit import parse_chapters, parse_metadata


def test_parse_chapter_start_and_end_seconds():
    tracks = parse_chapters(
        [
            {"title": "Intro", "start_seconds": 0, "end_seconds": 10},
            {"title": "Main", "start_seconds": 10, "end_seconds": 30},
        ]
    )
    assert [(track.title, track.start_seconds, track.end_seconds) for track in tracks] == [
        ("Intro", 0, 10),
        ("Main", 10, 30),
    ]


def test_parse_chapter_duration_as_end():
    tracks = parse_chapters([{"title": "Intro", "start": 5, "duration": 15}])
    assert tracks[0].end_seconds == 20


def test_parse_chapter_infers_missing_end_from_next_start():
    tracks = parse_chapters(
        [
            {"title": "Intro", "start": 0},
            {"title": "Next", "start": 12},
        ]
    )
    assert tracks[0].end_seconds == 12
    assert tracks[1].end_seconds is None


def test_parse_chapter_clamps_overlap_to_next_start():
    tracks = parse_chapters(
        [
            {"title": "Long", "start": 0, "end": 99},
            {"title": "Next", "start": 30, "end": 60},
        ]
    )
    assert tracks[0].end_seconds == 30


def test_parse_chapter_drops_zero_length_entries():
    tracks = parse_chapters(
        [
            {"title": "Bad", "start": 0, "end": 0},
            {"title": "Good", "start": 2, "end": 5},
        ]
    )
    assert [track.title for track in tracks] == ["Good"]
    assert tracks[0].index == 1


def test_parse_chapter_cleans_numbered_titles():
    tracks = parse_chapters([{"title": "01. Intro   ", "start": 0, "end": 5}])
    assert tracks[0].title == "Intro"


def test_parse_chapter_timestamp_strings():
    tracks = parse_chapters(
        [
            {"title": "Intro", "time": "01:02", "end_time": "01:10"},
            {"name": "Later", "timestamp": "01:02:03", "stop_time": "01:03:00"},
        ]
    )
    assert tracks[0].start_seconds == 62
    assert tracks[1].start_seconds == 3723


def test_parse_metadata_prefers_chapters_over_description():
    tracks = parse_metadata(
        chapters=[{"title": "Chapter", "start": 0, "end": 10}],
        description="00:00 Description",
        duration=100,
    )
    assert [track.title for track in tracks] == ["Chapter"]


def test_parse_metadata_falls_back_to_description_when_chapters_empty():
    tracks = parse_metadata(chapters=[], description="00:00 Description", duration=100)
    assert [track.title for track in tracks] == ["Description"]


def test_parse_chapter_ignores_invalid_entries():
    tracks = parse_chapters(
        [
            {"title": "No start"},
            {"start": 0},
            "bad",
            {"label": "Good", "start": 1, "end": 2},
        ]
    )
    assert [track.title for track in tracks] == ["Good"]
