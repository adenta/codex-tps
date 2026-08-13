"""Command-line interface for codex-tps."""

from __future__ import annotations

import argparse
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
import sys
from typing import Sequence

from codex_tps import __version__
from codex_tps.analysis import (
    CodexTpsError,
    analyze_rollout,
    find_rollout,
    resolve_codex_home,
)
from codex_tps.report import output_paths, write_chart, write_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="codex-tps",
        description=(
            "Export per-response effective tokens-per-second data from a Codex session."
        ),
    )
    parser.add_argument("session_id", help="Codex session UUID")
    parser.add_argument(
        "--codex-home",
        type=Path,
        help="Codex data directory (default: CODEX_HOME or ~/.codex)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path.cwd(),
        help="directory for the CSV and PNG (default: current directory)",
    )
    parser.add_argument(
        "--since",
        type=_parse_iso8601_timestamp,
        metavar="TIMESTAMP",
        help="include responses completed at or after this ISO 8601 timestamp",
    )
    parser.add_argument(
        "--until",
        type=_parse_iso8601_timestamp,
        metavar="TIMESTAMP",
        help="include responses completed at or before this ISO 8601 timestamp",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    arguments = parser.parse_args(argv)
    if (
        arguments.since is not None
        and arguments.until is not None
        and arguments.since > arguments.until
    ):
        parser.error("--since must be at or before --until")

    try:
        codex_home = resolve_codex_home(arguments.codex_home)
        rollout = find_rollout(codex_home, arguments.session_id)
        result = analyze_rollout(rollout, arguments.session_id, codex_home)
        samples = tuple(
            sample
            for sample in result.samples
            if (arguments.since is None or sample.completed_at >= arguments.since)
            and (arguments.until is None or sample.completed_at <= arguments.until)
        )
        if not samples:
            raise CodexTpsError(
                "no measurable model responses matched the requested time range"
            )
        result = replace(result, samples=samples)

        output_dir = arguments.output_dir.expanduser().resolve()
        csv_path, chart_path = output_paths(output_dir, result.session_id)
        write_csv(csv_path, result.samples)
        write_chart(chart_path, result)
    except (CodexTpsError, OSError) as error:
        parser.error(str(error))

    for warning in result.warnings:
        print(f"warning: {warning}", file=sys.stderr)

    median_tps = median(sample.effective_tps for sample in result.samples)
    print(f"Analyzed {len(result.samples):,} model responses from {result.session_id}")
    print(f"Median effective TPS: {median_tps:.1f}")
    print(f"CSV:   {csv_path}")
    print(f"Chart: {chart_path}")
    return 0


def _parse_iso8601_timestamp(value: str) -> datetime:
    normalized = value[:-1] + "+00:00" if value.endswith(("Z", "z")) else value
    try:
        timestamp = datetime.fromisoformat(normalized)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            f"invalid ISO 8601 timestamp: {value!r}"
        ) from error
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    return timestamp.astimezone(timezone.utc)


if __name__ == "__main__":
    raise SystemExit(main())
