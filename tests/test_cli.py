from __future__ import annotations

import csv
from pathlib import Path
import subprocess
import sys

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
    ("bounds", "expected_completed_at"),
    [
        (
            ["--since", "2026-08-13T12:00:05.001Z"],
            ["2026-08-13T12:00:19.001Z"],
        ),
        (
            ["--until", "2026-08-13T12:00:05Z"],
            ["2026-08-13T12:00:05.000Z"],
        ),
        (
            [
                "--since",
                "2026-08-13T08:00:05-04:00",
                "--until",
                "2026-08-13T12:00:19.001Z",
            ],
            ["2026-08-13T12:00:05.000Z", "2026-08-13T12:00:19.001Z"],
        ),
    ],
)
def test_cli_filters_responses_by_inclusive_completion_time(
    tmp_path: Path, bounds: list[str], expected_completed_at: list[str]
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
            *bounds,
        ]
    )

    assert exit_code == 0
    csv_path = output_dir / f"codex-tps-{SESSION_ID}.csv"
    with csv_path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert [row["completed_at"] for row in rows] == expected_completed_at


@pytest.mark.parametrize("entrypoint", ["console", "module"])
def test_time_filters_work_through_both_entrypoints(
    tmp_path: Path, entrypoint: str
) -> None:
    codex_home = tmp_path / "codex-home"
    output_dir = tmp_path / entrypoint
    rollout = codex_home / "sessions" / f"rollout-{SESSION_ID}.jsonl"
    write_rollout(rollout, sample_records())
    if entrypoint == "console":
        command = [str(Path(sys.executable).with_name("codex-tps"))]
    else:
        command = [sys.executable, "-m", "codex_tps"]

    completed = subprocess.run(
        [
            *command,
            SESSION_ID,
            "--codex-home",
            str(codex_home),
            "--output-dir",
            str(output_dir),
            "--since",
            "2026-08-13T12:00:19.001Z",
            "--until",
            "2026-08-13T12:00:19.001Z",
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert completed.returncode == 0, completed.stderr
    csv_path = output_dir / f"codex-tps-{SESSION_ID}.csv"
    with csv_path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    assert [row["completed_at"] for row in rows] == [
        "2026-08-13T12:00:19.001Z"
    ]


@pytest.mark.parametrize(
    "arguments",
    [
        ["--since", "not-a-timestamp"],
        ["--until", "2026-08-13T12:00:00"],
        [
            "--since",
            "2026-08-13T12:00:01Z",
            "--until",
            "2026-08-13T12:00:00Z",
        ],
    ],
)
def test_cli_rejects_invalid_time_filters(arguments: list[str]) -> None:
    with pytest.raises(SystemExit) as raised:
        main([SESSION_ID, *arguments])

    assert raised.value.code == 2
