from mixsplit import sanitize_filename


def test_replaces_windows_unsafe_characters():
    result = sanitize_filename('A/B\\C:D*E?F"G<H>I|J')
    assert result == "A B C D E F G H I J"
    assert not any(char in result for char in '/\\:*?"<>|')


def test_collapses_whitespace():
    assert sanitize_filename("One\t \nTwo   Three") == "One Two Three"


def test_strips_trailing_dots_and_spaces():
    assert sanitize_filename("Title.   ") == "Title"


def test_empty_string_becomes_track():
    assert sanitize_filename("") == "track"


def test_none_becomes_track():
    assert sanitize_filename(None) == "track"


def test_only_trimmed_punctuation_becomes_track():
    assert sanitize_filename("   ...   ") == "track"


def test_reserved_name_is_avoided():
    assert sanitize_filename("CON") == "CON_"


def test_reserved_name_with_extension_is_avoided():
    assert sanitize_filename("COM1.mp3") == "COM1_.mp3"


def test_reserved_name_matching_is_case_insensitive():
    assert sanitize_filename("nul") == "nul_"


def test_unicode_is_preserved():
    assert sanitize_filename("Cafe del Mar \u2605") == "Cafe del Mar \u2605"


def test_long_filename_is_capped_and_extension_preserved():
    result = sanitize_filename(f"{'A' * 220}.mp3")
    assert len(result) <= 180
    assert result.endswith(".mp3")
