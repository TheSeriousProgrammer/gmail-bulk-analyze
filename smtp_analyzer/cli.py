from __future__ import annotations

import argparse
import mailbox
from pathlib import Path

from smtp_analyzer.analysis import chart_labels_and_values, summarize_senders
from smtp_analyzer.charting import write_pie_chart
from smtp_analyzer.parser import parse_email
from smtp_analyzer.reporting import write_sender_summary, write_unsubscribe_report


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze a local MBOX email export.")
    parser.add_argument("mbox", type=Path, help="Path to the .mbox file exported from Gmail/Takeout")
    parser.add_argument("--limit", type=int, default=None, help="Analyze only the first N messages from the MBOX")
    parser.add_argument("--output-dir", type=Path, default=Path("output"), help="Directory for generated reports")
    parser.add_argument(
        "--min-chart-percentage",
        type=float,
        default=2.0,
        help="Group senders below this percentage into Other",
    )
    args = parser.parse_args()

    if not args.mbox.exists():
        parser.error(f"MBOX file does not exist: {args.mbox}")

    parsed_emails = []
    mbox = mailbox.mbox(args.mbox)
    try:
        for index, message in enumerate(mbox):
            if args.limit is not None and index >= args.limit:
                break
            parsed_emails.append(parse_email(message))
    finally:
        mbox.close()

    summaries = summarize_senders(parsed_emails)
    labels, values = chart_labels_and_values(summaries, args.min_chart_percentage)

    sender_summary_path = args.output_dir / "sender_summary.csv"
    unsubscribe_report_path = args.output_dir / "unsubscribe_report.csv"
    chart_path = args.output_dir / "sender_pie_chart.png"

    write_sender_summary(sender_summary_path, summaries)
    write_unsubscribe_report(unsubscribe_report_path, parsed_emails)
    write_pie_chart(labels, values, chart_path)

    messages_with_unsubscribe = sum(1 for email in parsed_emails if email.unsubscribe_candidates)
    print(f"Analyzed {len(parsed_emails)} messages")
    print(f"Found {len(summaries)} unique senders")
    print(f"Found unsubscribe signals in {messages_with_unsubscribe} messages")
    print(f"Wrote {sender_summary_path}")
    print(f"Wrote {unsubscribe_report_path}")
    print(f"Wrote {chart_path}")

    if summaries:
        print("\nTop senders:")
        for summary in summaries[:10]:
            print(f"- {summary.sender}: {summary.count} messages ({summary.percentage:.1f}%)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
