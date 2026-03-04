"""CSV export utilities."""

from __future__ import annotations

import csv
import io
from typing import Any

from .models import SpeakerRecord
from .normalizer import aggregate_by_company

SPEAKER_COLUMNS = [
    "company_normalized",
    "speaker_name",
    "company_raw",
    "speaker_title",
    "conference_name",
    "conference_year",
    "session_title",
    "session_id",
    "session_type",
    "session_date",
    "source_url",
    "confidence_score",
]

COMPANY_COLUMNS = [
    "company_normalized",
    "speaker_count",
    "speakers",
    "titles",
    "sessions",
]


def export_speakers_csv(records: list[SpeakerRecord]) -> str:
    """Export one-row-per-speaker CSV."""
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=SPEAKER_COLUMNS, extrasaction="ignore")
    writer.writeheader()
    for record in records:
        writer.writerow(record.to_dict())
    return output.getvalue()


def export_companies_csv(records: list[SpeakerRecord]) -> str:
    """Export one-row-per-company CSV."""
    rows = aggregate_by_company(records)
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=COMPANY_COLUMNS, extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return output.getvalue()
