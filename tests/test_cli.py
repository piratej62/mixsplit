import json

from mixsplit.cli import main


def test_cli_plan_outputs_json_shape(tmp_path, capsys):
    metadata = tmp_path / "metadata.json"
    metadata.write_text(
        json.dumps(
            {
                "description": "00:00 Intro\n01:00 Last",
                "duration": 120,
                "album": "Mix",
                "artist": "DJ",
                "year": 2026,
                "source_url": "https://example.test/mix",
                "ext": "wav",
            }
        ),
        encoding="utf-8",
    )

    assert main(["plan", str(metadata)]) == 0
    output = json.loads(capsys.readouterr().out)
    assert set(output[0]) == {"track", "ffmpeg_argv", "output_filename", "tag_set"}
    assert output[0]["output_filename"] == "01 - Intro.wav"
    assert output[0]["tag_set"]["date"] == "2026"


def test_cli_plan_prefers_chapters_over_description(tmp_path, capsys):
    metadata = tmp_path / "metadata.json"
    metadata.write_text(
        json.dumps(
            {
                "chapters": [{"title": "Chapter", "start": 0, "end": 10}],
                "description": "00:00 Description",
                "album": "Mix",
                "artist": "DJ",
            }
        ),
        encoding="utf-8",
    )

    assert main(["plan", str(metadata)]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output[0]["track"]["title"] == "Chapter"


def test_cli_plan_uses_metadata_extension(tmp_path, capsys):
    metadata = tmp_path / "metadata.json"
    metadata.write_text(
        json.dumps({"description": "00:00 Intro", "album": "Mix", "artist": "DJ", "ext": "flac"}),
        encoding="utf-8",
    )

    assert main(["plan", str(metadata)]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output[0]["output_filename"].endswith(".flac")


def test_cli_plan_includes_ffmpeg_argv(tmp_path, capsys):
    metadata = tmp_path / "metadata.json"
    metadata.write_text(
        json.dumps(
            {
                "description": "00:00 Intro\n00:30 Second",
                "duration": 60,
                "album": "Mix",
                "artist": "DJ",
            }
        ),
        encoding="utf-8",
    )

    assert main(["plan", str(metadata)]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output[0]["ffmpeg_argv"][:6] == ["ffmpeg", "-y", "-i", "<INPUT>", "-ss", "0.000"]
    assert output[0]["ffmpeg_argv"][-1] == "<OUT>"


def test_cli_plan_handles_chapter_only_open_final(tmp_path, capsys):
    metadata = tmp_path / "metadata.json"
    metadata.write_text(
        json.dumps({"chapters": [{"title": "Intro", "start": 0}], "album": "Mix", "artist": "DJ"}),
        encoding="utf-8",
    )

    assert main(["plan", str(metadata)]) == 0
    output = json.loads(capsys.readouterr().out)
    assert "-to" not in output[0]["ffmpeg_argv"]
