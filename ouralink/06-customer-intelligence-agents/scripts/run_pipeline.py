#!/usr/bin/env python
"""CLI to sync a real connector — this is what a Railway cron job (or `make sync-reddit`)
invokes. There is no sample/demo mode: every run pulls or reads actual configured data.

Examples:
    python scripts/run_pipeline.py --connector reddit --source-name reddit_parenting \\
        --subreddits Parenting,daddit --query "calendar app"

    python scripts/run_pipeline.py --connector hacker_news --source-name hn_parenting \\
        --query "parenting app" --tags "(story,comment)"

    python scripts/run_pipeline.py --connector rss --source-name blog_x \\
        --feed-url https://example.com/feed

    python scripts/run_pipeline.py --connector csv --source-name q3_support_export \\
        --file /path/to/real_export.csv --text-column body --id-column ticket_id

    python scripts/run_pipeline.py --connector transcript --source-name interview_2026_07 \\
        --file /path/to/real_interview.txt --participant "P07"

    python scripts/run_pipeline.py --connector app_store_reviews --source-name asr_ouralink \\
        --app-id 1234567890 --key-id ABC123 --issuer-id xxxx-xxxx --private-key-path AuthKey_ABC123.p8

    python scripts/run_pipeline.py --connector google_play_reviews --source-name gpr_ouralink \\
        --package-name com.ouralink.app --service-account-json-path play-sa.json
"""

import argparse
import sys

from src.core.logging import configure_logging, get_logger
from src.core.schemas import ConnectorType
from src.database.session import get_session_factory
from src.ingestion.orchestrator import get_or_create_source, sync_source

configure_logging()
logger = get_logger(__name__)

_CONNECTOR_CHOICES = [c.value for c in ConnectorType if c != ConnectorType.MANUAL_IMPORT]


def _build_config(args: argparse.Namespace) -> dict:
    if args.connector == "reddit":
        if not args.subreddits:
            sys.exit("--subreddits is required for the reddit connector")
        return {
            "subreddits": [s.strip() for s in args.subreddits.split(",") if s.strip()],
            "query": args.query,
            "limit": args.limit,
        }
    if args.connector == "hacker_news":
        return {"query": args.query or "", "tags": args.tags, "limit": args.limit}
    if args.connector == "rss":
        if not args.feed_url:
            sys.exit("--feed-url is required for the rss connector")
        return {"feed_url": args.feed_url, "limit": args.limit}
    if args.connector == "csv":
        if not args.file or not args.text_column:
            sys.exit("--file and --text-column are required for the csv connector")
        return {
            "file_path": args.file,
            "text_column": args.text_column,
            "id_column": args.id_column,
            "author_column": args.author_column,
            "date_column": args.date_column,
        }
    if args.connector == "transcript":
        if not args.file:
            sys.exit("--file is required for the transcript connector")
        return {
            "file_path": args.file,
            "participant": args.participant,
            "interview_date": args.interview_date,
        }
    if args.connector == "app_store_reviews":
        if not (args.app_id and args.key_id and args.issuer_id and args.private_key_path):
            sys.exit(
                "--app-id, --key-id, --issuer-id, and --private-key-path are required "
                "for the app_store_reviews connector"
            )
        return {
            "app_id": args.app_id,
            "key_id": args.key_id,
            "issuer_id": args.issuer_id,
            "private_key_path": args.private_key_path,
            "limit": args.limit,
        }
    if args.connector == "google_play_reviews":
        if not (args.package_name and args.service_account_json_path):
            sys.exit(
                "--package-name and --service-account-json-path are required "
                "for the google_play_reviews connector"
            )
        return {
            "package_name": args.package_name,
            "service_account_json_path": args.service_account_json_path,
            "limit": args.limit,
        }
    sys.exit(
        f"Unsupported --connector {args.connector!r}. Use manual imports via the API for Quora/forum text."
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--connector", required=True, choices=_CONNECTOR_CHOICES)
    parser.add_argument("--source-name", required=True)
    parser.add_argument("--limit", type=int, default=100)
    # reddit / hacker_news
    parser.add_argument("--subreddits", help="comma-separated, reddit only")
    parser.add_argument("--query", help="keyword filter, reddit/hacker_news only")
    parser.add_argument("--tags", default="(story,comment)", help="hacker_news only")
    # rss
    parser.add_argument("--feed-url", help="rss only")
    # csv / transcript
    parser.add_argument("--file", help="path to a real CSV/Excel or transcript file")
    parser.add_argument("--text-column", help="csv only")
    parser.add_argument("--id-column", help="csv only")
    parser.add_argument("--author-column", help="csv only")
    parser.add_argument("--date-column", help="csv only")
    parser.add_argument("--participant", help="transcript only")
    parser.add_argument("--interview-date", help="transcript only")
    # app_store_reviews
    parser.add_argument("--app-id", help="app_store_reviews only")
    parser.add_argument("--key-id", help="app_store_reviews only")
    parser.add_argument("--issuer-id", help="app_store_reviews only")
    parser.add_argument("--private-key-path", help="app_store_reviews only")
    # google_play_reviews
    parser.add_argument("--package-name", help="google_play_reviews only")
    parser.add_argument("--service-account-json-path", help="google_play_reviews only")
    args = parser.parse_args()

    config = _build_config(args)
    db = get_session_factory()()
    try:
        source = get_or_create_source(db, ConnectorType(args.connector), args.source_name, config)
        run = sync_source(db, source)
        logger.info(
            "pipeline_run_complete",
            source_name=args.source_name,
            items_ingested=run.items_ingested,
            status=run.status,
        )
        print(f"Ingested {run.items_ingested} item(s). Run status: {run.status}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
