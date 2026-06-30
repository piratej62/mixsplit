import pytest

from mixsplit import AlbumMeta, Track, plan


def test_plan_builds_ffmpeg_argv_with_end():
    tracks = [Track(1, "Intro", 0, 10), Track(2, "Last", 10, None)]
    item = plan(tracks, AlbumMeta(album="Mix", artist="DJ"))[0]
    assert item.ffmpeg_argv == [
        "ffmpeg",
        "-y",
        "-i",
        "<INPUT>",
        "-ss",
        "0.000",
        "-to",
        "10.000",
        "-c",
        "copy",
        "<OUT>",
    ]


def test_plan_omits_to_for_open_ended_final_track():
    tracks = [Track(1, "Intro", 0, None)]
    item = plan(tracks, AlbumMeta(album="Mix", artist="DJ"))[0]
    assert "-to" not in item.ffmpeg_argv


def test_plan_sanitizes_output_filename_and_pads_small_totals():
    tracks = [Track(1, "A/B", 0, 10), Track(2, "C", 10, None)]
    item = plan(tracks, AlbumMeta(album="Mix", artist="DJ"))[0]
    assert item.output_filename == "01 - A B.mp3"


def test_plan_uses_total_digit_width_when_total_is_large():
    tracks = [
        Track(index, f"T{index}", float(index), float(index + 1))
        for index in range(1, 100)
    ]
    tracks.append(Track(100, "T100", 100.0, None))
    items = plan(tracks, AlbumMeta(album="Mix", artist="DJ"))
    assert items[0].output_filename.startswith("001 - ")
    assert items[-1].output_filename.startswith("100 - ")


def test_plan_accepts_extension_with_leading_dot():
    tracks = [Track(1, "Intro", 0, None)]
    item = plan(tracks, AlbumMeta(album="Mix", artist="DJ"), ext=".flac")[0]
    assert item.output_filename == "01 - Intro.flac"


def test_plan_tag_set_includes_date_when_year_present():
    tracks = [Track(1, "Intro", 0, None)]
    item = plan(tracks, AlbumMeta(album="Mix", artist="DJ", year=2026))[0]
    assert item.tag_set["date"] == "2026"


def test_plan_rejects_negative_start():
    with pytest.raises(ValueError, match="before zero"):
        plan([Track(1, "Bad", -1, None)], AlbumMeta(album="Mix", artist="DJ"))


def test_plan_rejects_end_before_start():
    with pytest.raises(ValueError, match="end must be greater"):
        plan([Track(1, "Bad", 10, 9)], AlbumMeta(album="Mix", artist="DJ"))


def test_plan_rejects_equal_start_and_end():
    with pytest.raises(ValueError, match="end must be greater"):
        plan([Track(1, "Bad", 10, 10)], AlbumMeta(album="Mix", artist="DJ"))


def test_plan_rejects_overlap():
    tracks = [Track(1, "One", 0, 10), Track(2, "Two", 9, None)]
    with pytest.raises(ValueError, match="overlaps"):
        plan(tracks, AlbumMeta(album="Mix", artist="DJ"))


def test_plan_rejects_non_final_open_end():
    tracks = [Track(1, "One", 0, None), Track(2, "Two", 10, None)]
    with pytest.raises(ValueError, match="only the final"):
        plan(tracks, AlbumMeta(album="Mix", artist="DJ"))


def test_plan_rejects_unsorted_tracks():
    tracks = [Track(1, "Late", 10, 20), Track(2, "Early", 0, None)]
    with pytest.raises(ValueError, match="sorted"):
        plan(tracks, AlbumMeta(album="Mix", artist="DJ"))


def test_plan_allows_empty_track_list():
    assert plan([], AlbumMeta(album="Mix", artist="DJ")) == []
