from mixsplit import AlbumMeta, Track, build_tag_set


def test_build_tag_set_includes_core_fields():
    tags = build_tag_set(Track(1, "Intro", 0, 10), AlbumMeta("Mix", "DJ"), total=3)
    assert tags == {
        "title": "Intro",
        "artist": "DJ",
        "album": "Mix",
        "tracknumber": "1/3",
    }


def test_build_tag_set_omits_date_when_year_missing():
    tags = build_tag_set(Track(1, "Intro", 0, 10), AlbumMeta("Mix", "DJ"), total=1)
    assert "date" not in tags


def test_build_tag_set_stringifies_year():
    tags = build_tag_set(Track(2, "Song", 10, None), AlbumMeta("Mix", "DJ", 2026), total=4)
    assert tags["date"] == "2026"
    assert tags["tracknumber"] == "2/4"


def test_build_tag_set_does_not_emit_source_url_as_id3_field():
    tags = build_tag_set(
        Track(1, "Intro", 0, 10),
        AlbumMeta("Mix", "DJ", source_url="https://example.test"),
        total=1,
    )
    assert "source_url" not in tags
