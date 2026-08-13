from __future__ import annotations

import csv
from pathlib import Path

import pytest

from codex_tps.cli import main
from test_analysis import SESSION_ID, sample_records, write_rollout


def test_cli_writes_csv_and_png(tmp_path: Path, capsys) -> None:
    codex_home = tmp_path / "codex-home"
    output_dir = tmp_path / "reports"
    rollout = (
        codex_home
        / "sessions"
        / "2026"
        / "08"
        / "13"
        / f"rollout-{SESSION_ID}.jsonl"
    )
    write_rollout(rollout, sample_records())

    exit_code = main(
        [
            SESSION_ID,
            "--codex-home",
            str(codex_home),
            "--output-dir",
            str(output_dir),
        ]
    )

    assert exit_code == 0
    csv_path = output_dir / f"codex-tps-{SESSION_ID}.csv"
    png_path = output_dir / f"codex-tps-{SESSION_ID}.png"
    assert csv_path.is_file()
    assert png_path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    assert png_path.stat().st_size > 10_000

    with csv_path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 2
    assert rows[0]["effective_tps"] == "25.000000"
    assert rows[0]["visible_output_tokens"] == "60"

    output = capsys.readouterr().out
    assert "Analyzed 2 model responses" in output
    assert "Median effective TPS: 22.5" in output


@pytest.mark.parametrize(
    ("time_arguments", "expected_response_indexes"),
    [
        (["--since", "2026-08-13T12:00:19.001Z"], ["2"]),
        (["--until", "2026-08-13T12:00:05Z"], ["1"]),
        (
            [
                "--since",
                "2026-08-13T08:00:05-04:00",
                "--until",
                "2026-08-13T12:00:19.001Z",
            ],
            ["1", "2"],
        ),
    ],
)
def test_cli_filters_responses_by_inclusive_completion_time(
    tmp_path: Path,
    time_arguments: list[str],
    expected_response_indexes: list[str],
) -> None:
    codex_home = tmp_path / "codex-home"
    output_dir = tmp_path / "reports"
    rollout = codex_home / "sessions" / f"rollout-{SESSION_ID}.jsonl"
    write_rollout(rollout, sample_records())

    exit_code = main(
        [
            SESSION_ID,
            "--codex-home",
            str(codex_home),
            "--output-dir",
            str(output_dir),
            *time_arguments,
        ]
    )

    assert exit_code == 0
    csv_path = output_dir / f"codex-tps-{SESSION_ID}.csv"
    with csv_path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert [row["response_index"] for row in rows] == expected_response_indexes


def test_cli_rejects_invalid_time_range(tmp_path: Path, capsys) -> None:
    with pytest.raises(SystemExit, match="2"):
        main(
            [
                SESSION_ID,
                "--codex-home",
                str(tmp_path),
                "--since",
                "2026-08-13T12:00:20Z",
                "--until",
                "2026-08-13T12:00:10Z",
            ]
        )

    assert (
        "--since must be earlier than or equal to --until"
        in capsys.readouterr().err
    )


def test_cli_rejects_timestamp_without_timezone() -> None:
    with pytest.raises(SystemExit, match="2"):
        main([SESSION_ID, "--since", "2026-08-13T12:00:00"])


def test_cli_rejects_time_range_without_responses(
    tmp_path: Path, capsys
) -> None:
    codex_home = tmp_path / "codex-home"
    output_dir = tmp_path / "reports"
    rollout = codex_home / "sessions" / f"rollout-{SESSION_ID}.jsonl"
    write_rollout(rollout, sample_records())

    with pytest.raises(SystemExit, match="2"):
        main(
            [
                SESSION_ID,
                "--codex-home",
                str(codex_home),
                "--output-dir",
                str(output_dir),
                "--since",
                "2026-08-13T13:00:00Z",
            ]
        )

    assert "no model responses matched" in capsys.readouterr().err
    assert not output_dir.exists()
