#!/usr/bin/env python
"""Generate a weekly or monthly report from whatever has actually been ingested so far.
Writes markdown to reports_output/ (gitignored) and prints it to stdout."""

import argparse
from datetime import UTC, datetime
from pathlib import Path

from src.core.logging import configure_logging, get_logger
from src.database.session import get_session_factory
from src.pipelines.reporting_graph import run_reporting_graph

configure_logging()
logger = get_logger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--type", choices=["weekly", "monthly"], default="weekly")
    parser.add_argument("--output-dir", default="reports_output")
    args = parser.parse_args()

    db = get_session_factory()()
    try:
        content_md = run_reporting_graph(db, report_type=args.type)
    finally:
        db.close()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(exist_ok=True)
    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    output_path = output_dir / f"{args.type}_report_{timestamp}.md"
    output_path.write_text(content_md)

    logger.info("report_generated", type=args.type, output_path=str(output_path))
    print(content_md)
    print(f"\n--- saved to {output_path} ---")


if __name__ == "__main__":
    main()
