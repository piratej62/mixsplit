from mixsplit import parse_description


def test_parse_m_ss_lines_and_infer_ends():
    tracks = parse_description("0:00 Intro\n2:03 First\n5:00 Last", duration=420)
    assert [(t.title, t.start_seconds, t.end_seconds) for t in tracks] == [
        ("Intro", 0, 123),
        ("First", 123, 300),
        ("Last", 300, 420),
    ]


def test_parse_mm_ss_dash_title():
    tracks = parse_description("00:00 - Intro\n03:30 - Tune")
    assert tracks[0].title == "Intro"
    assert tracks[1].start_seconds == 210


def test_parse_hh_mm_ss_unicode_dash_title():
    tracks = parse_description("01:02:03 \u2014 Deep Cut")
    assert tracks[0].start_seconds == 3723
    assert tracks[0].title == "Deep Cut"


def test_numbered_lists_are_supported():
    tracks = parse_description("1. 00:00 - One\n02) 00:30 - Two")
    assert [track.title for track in tracks] == ["One", "Two"]


def test_hyphen_numbered_lists_are_supported():
    tracks = parse_description("01 - 00:00 Opener\n02 - 01:00 Follow Up")
    assert [track.title for track in tracks] == ["Opener", "Follow Up"]


def test_bullets_are_supported():
    tracks = parse_description("\u2022 00:00 One\n* 01:00 Two\n- 02:00 Three")
    assert [track.title for track in tracks] == ["One", "Two", "Three"]


def test_ignores_non_track_lines():
    tracks = parse_description("Track list below\n00:00 Intro\nlisten at 03:00\n04:00")
    assert len(tracks) == 1
    assert tracks[0].title == "Intro"


def test_sorts_out_of_order_and_reindexes():
    tracks = parse_description("05:00 Late\n00:00 Early\n03:00 Middle")
    assert [(track.index, track.title) for track in tracks] == [
        (1, "Early"),
        (2, "Middle"),
        (3, "Late"),
    ]


def test_deduplicates_duplicate_start_times():
    tracks = parse_description("00:00 Intro\n00:00 Duplicate\n02:00 Two", duration=180)
    assert [track.title for track in tracks] == ["Intro", "Two"]
    assert tracks[0].end_seconds == 120


def test_final_track_without_duration_is_open_ended():
    tracks = parse_description("00:00 Intro\n01:00 Last")
    assert tracks[-1].end_seconds is None


def test_duration_equal_to_start_drops_zero_length_final_track():
    assert parse_description("00:00 Intro", duration=0) == []


def test_strips_numbering_from_title_after_timestamp():
    tracks = parse_description("00:00 01. Intro\n01:00 2) Second")
    assert [track.title for track in tracks] == ["Intro", "Second"]


def test_unicode_dash_separator_is_removed():
    tracks = parse_description("00:00 \u2013 Intro\n01:00 \u2212 Second")
    assert [track.title for track in tracks] == ["Intro", "Second"]


def test_long_minute_timestamp_is_supported():
    tracks = parse_description("75:00 Marathon")
    assert tracks[0].start_seconds == 4500
