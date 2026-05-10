from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass

from smtp_analyzer.parser import ParsedEmail


@dataclass(frozen=True)
class SenderSummary:
    sender: str
    email: str
    domain: str
    count: int
    percentage: float
    messages_with_unsubscribe: int


def summarize_senders(parsed_emails: list[ParsedEmail]) -> list[SenderSummary]:
    total = len(parsed_emails)
    sender_counts: Counter[str] = Counter(email.sender.display for email in parsed_emails)
    sender_meta: dict[str, ParsedEmail] = {}
    unsubscribe_counts: dict[str, int] = defaultdict(int)

    for email in parsed_emails:
        sender_meta.setdefault(email.sender.display, email)
        if email.unsubscribe_candidates:
            unsubscribe_counts[email.sender.display] += 1

    summaries = []
    for sender, count in sender_counts.most_common():
        sample = sender_meta[sender]
        summaries.append(
            SenderSummary(
                sender=sender,
                email=sample.sender.email,
                domain=sample.sender.domain,
                count=count,
                percentage=(count / total * 100) if total else 0,
                messages_with_unsubscribe=unsubscribe_counts[sender],
            )
        )
    return summaries


def chart_labels_and_values(summaries: list[SenderSummary], min_percentage: float) -> tuple[list[str], list[int]]:
    labels: list[str] = []
    values: list[int] = []
    other_count = 0

    for summary in summaries:
        if summary.percentage < min_percentage:
            other_count += summary.count
        else:
            labels.append(summary.sender)
            values.append(summary.count)

    if other_count:
        labels.append("Other")
        values.append(other_count)

    return labels, values
