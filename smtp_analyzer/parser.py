from __future__ import annotations

import re
from dataclasses import dataclass
from email.header import decode_header, make_header
from email.message import Message
from email.utils import getaddresses, parsedate_to_datetime
from html import unescape
from typing import Iterable

from bs4 import BeautifulSoup


URL_RE = re.compile(r"https?://[^\s<>'\")]+", re.IGNORECASE)
UNSUBSCRIBE_HINT_RE = re.compile(
    r"unsubscribe|opt[ -]?out|email preferences|manage preferences|subscription preferences",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Sender:
    name: str
    email: str
    domain: str
    display: str


@dataclass(frozen=True)
class UnsubscribeCandidate:
    source: str
    value: str


@dataclass(frozen=True)
class ParsedEmail:
    subject: str
    date: str
    sender: Sender
    unsubscribe_candidates: list[UnsubscribeCandidate]


def parse_email(message: Message) -> ParsedEmail:
    sender = parse_sender(message.get("From", ""))
    candidates = list(_unsubscribe_from_headers(message))
    candidates.extend(_unsubscribe_from_body(message))

    return ParsedEmail(
        subject=_decode_header_value(message.get("Subject", "")),
        date=_format_date(message.get("Date", "")),
        sender=sender,
        unsubscribe_candidates=_dedupe_candidates(candidates),
    )


def parse_sender(from_header: str) -> Sender:
    addresses = getaddresses([from_header])
    name, email_address = addresses[0] if addresses else ("", "")
    name = _decode_header_value(name).strip()
    email_address = email_address.strip().lower()
    domain = email_address.split("@", 1)[1] if "@" in email_address else "unknown"

    if name and email_address:
        display = f"{name} <{email_address}>"
    elif email_address:
        display = email_address
    elif name:
        display = name
    else:
        display = "Unknown Sender"

    return Sender(name=name, email=email_address or "unknown", domain=domain, display=display)


def _unsubscribe_from_headers(message: Message) -> Iterable[UnsubscribeCandidate]:
    for header_name in ("List-Unsubscribe", "List-Unsubscribe-Post"):
        raw_value = message.get(header_name)
        if not raw_value:
            continue
        decoded = _decode_header_value(raw_value)
        for item in _split_header_links(decoded):
            yield UnsubscribeCandidate(source=header_name, value=item)


def _unsubscribe_from_body(message: Message) -> list[UnsubscribeCandidate]:
    candidates: list[UnsubscribeCandidate] = []

    for content_type, body in _message_bodies(message):
        if content_type == "text/html":
            candidates.extend(_unsubscribe_from_html(body))
        else:
            candidates.extend(_unsubscribe_from_text(body))

    return candidates


def _message_bodies(message: Message) -> Iterable[tuple[str, str]]:
    if message.is_multipart():
        parts = message.walk()
    else:
        parts = [message]

    for part in parts:
        content_type = part.get_content_type()
        if content_type not in {"text/plain", "text/html"}:
            continue
        if part.get_content_disposition() == "attachment":
            continue

        payload = part.get_payload(decode=True)
        if payload is None:
            raw_payload = part.get_payload()
            if isinstance(raw_payload, str):
                yield content_type, raw_payload
            continue

        charset = part.get_content_charset() or "utf-8"
        try:
            yield content_type, payload.decode(charset, errors="replace")
        except LookupError:
            yield content_type, payload.decode("utf-8", errors="replace")


def _unsubscribe_from_html(html: str) -> list[UnsubscribeCandidate]:
    soup = BeautifulSoup(html, "html.parser")
    candidates: list[UnsubscribeCandidate] = []

    for anchor in soup.find_all("a"):
        href = anchor.get("href")
        text = anchor.get_text(" ", strip=True)
        combined = f"{text} {href or ''}"
        if href and UNSUBSCRIBE_HINT_RE.search(combined):
            candidates.append(UnsubscribeCandidate(source="body-html", value=unescape(href)))

    text = soup.get_text(" ", strip=True)
    candidates.extend(_unsubscribe_from_text(text))
    return candidates


def _unsubscribe_from_text(text: str) -> list[UnsubscribeCandidate]:
    candidates: list[UnsubscribeCandidate] = []
    for match in UNSUBSCRIBE_HINT_RE.finditer(text):
        window = text[max(0, match.start() - 300) : match.end() + 500]
        urls = URL_RE.findall(window)
        for url in urls:
            candidates.append(UnsubscribeCandidate(source="body-text", value=url.rstrip(".,;]")))
    return candidates


def _split_header_links(value: str) -> list[str]:
    links = re.findall(r"<([^>]+)>", value)
    if links:
        return [link.strip() for link in links if link.strip()]
    return [item.strip() for item in value.split(",") if item.strip()]


def _dedupe_candidates(candidates: Iterable[UnsubscribeCandidate]) -> list[UnsubscribeCandidate]:
    seen: set[tuple[str, str]] = set()
    deduped: list[UnsubscribeCandidate] = []
    for candidate in candidates:
        key = (candidate.source, candidate.value)
        if key in seen:
            continue
        seen.add(key)
        deduped.append(candidate)
    return deduped


def _decode_header_value(value: str) -> str:
    if not value:
        return ""
    try:
        return str(make_header(decode_header(value)))
    except Exception:
        return value


def _format_date(value: str) -> str:
    if not value:
        return ""
    try:
        return parsedate_to_datetime(value).isoformat()
    except Exception:
        return value
