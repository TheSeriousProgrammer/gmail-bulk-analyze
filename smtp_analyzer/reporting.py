from __future__ import annotations

import csv
from pathlib import Path

from smtp_analyzer.analysis import SenderSummary
from smtp_analyzer.parser import ParsedEmail


def write_sender_summary(path: Path, summaries: list[SenderSummary]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["sender", "email", "domain", "count", "percentage", "messages_with_unsubscribe"],
        )
        writer.writeheader()
        for summary in summaries:
            writer.writerow(
                {
                    "sender": summary.sender,
                    "email": summary.email,
                    "domain": summary.domain,
                    "count": summary.count,
                    "percentage": f"{summary.percentage:.2f}",
                    "messages_with_unsubscribe": summary.messages_with_unsubscribe,
                }
            )


def write_unsubscribe_report(path: Path, parsed_emails: list[ParsedEmail]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["sender", "sender_email", "date", "subject", "source", "unsubscribe_value"],
        )
        writer.writeheader()
        for parsed_email in parsed_emails:
            for candidate in parsed_email.unsubscribe_candidates:
                writer.writerow(
                    {
                        "sender": parsed_email.sender.display,
                        "sender_email": parsed_email.sender.email,
                        "date": parsed_email.date,
                        "subject": parsed_email.subject,
                        "source": candidate.source,
                        "unsubscribe_value": candidate.value,
                    }
                )
