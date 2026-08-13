from __future__ import annotations

import csv
from pathlib import Path
import runpy
import sys

import pytest

import codex_tps.cli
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
    ("bounds", "expected_indexes"),
    [
        (["--since", "2026-08-13T12:00:05.001Z"], [2]),
        (["--until", "2026-08-13T12:00:05Z"], [1]),
        (
            [
                "--since",
                "2026-08-13T08:00:05-04:00",
                "--until",
                "2026-08-13T12:00:05",
            ],
            [1],
        ),
    ],
)
def test_cli_filters_response_completion_times_inclusively(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    bounds: list[str],
    expected_indexes: list[int],
) -> None:
    codex_home = tmp_path / "codex-home"
    output_dir = tmp_path / "reports"
    rollout = codex_home / "sessions" / f"rollout-{SESSION_ID}.jsonl"
    write_rollout(rollout, sample_records())
    monkeypatch.setattr(codex_tps.cli, "write_chart", lambda path, result: None)

    exit_code = main(
        [
            SESSION_ID,
            "--codex-home",
            str(codex_home),
            "--output-dir",
            str(output_dir),
            *bounds,
        ]
    )

    assert exit_code == 0
    csv_path = output_dir / f"codex-tps-{SESSION_ID}.csv"
    with csv_path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert [int(row["response_index"]) for row in rows] == expected_indexes


def test_cli_rejects_invalid_or_reversed_time_ranges(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    output_dir = tmp_path / "reports"
    with pytest.raises(SystemExit, match="2"):
        main([SESSION_ID, "--since", "not-a-time", "--output-dir", str(output_dir)])
    assert "invalid ISO 8601 timestamp" in capsys.readouterr().err

    with pytest.raises(SystemExit, match="2"):
        main(
            [
                SESSION_ID,
                "--since",
                "2026-08-14T00:00:00Z",
                "--until",
                "2026-08-13T00:00:00Z",
                "--output-dir",
                str(output_dir),
            ]
        )
    assert "--since must be at or before --until" in capsys.readouterr().err
    assert not output_dir.exists()


def test_module_entry_point_supports_time_filters(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    codex_home = tmp_path / "codex-home"
    output_dir = tmp_path / "reports"
    rollout = codex_home / "sessions" / f"rollout-{SESSION_ID}.jsonl"
    write_rollout(rollout, sample_records())
    monkeypatch.setattr(codex_tps.cli, "write_chart", lambda path, result: None)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "python -m codex_tps",
            SESSION_ID,
            "--codex-home",
            str(codex_home),
            "--output-dir",
            str(output_dir),
            "--since",
            "2026-08-13T12:00:05Z",
            "--until",
            "2026-08-13T12:00:05Z",
        ],
    )

    with pytest.raises(SystemExit) as exit_info:
        runpy.run_module("codex_tps", run_name="__main__")

    assert exit_info.value.code == 0
    csv_path = output_dir / f"codex-tps-{SESSION_ID}.csv"
    with csv_path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert [int(row["response_index"]) for row in rows] == [1]
