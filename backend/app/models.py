"""Data models for the conference speaker CSV app."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class SpeakerRecord:
    """One speaker-session occurrence."""

    company_normalized: str = ""
    speaker_name: str = ""
    company_raw: str = ""
    speaker_title: str = ""
    conference_name: str = ""
    conference_year: str = ""
    session_title: str = ""
    session_id: str = ""
    session_type: str = ""
    session_date: str = ""
    source_url: str = ""
    confidence_score: float = 1.0

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class CompanyRow:
    """Aggregated row: one per company."""

    company_normalized: str = ""
    speaker_count: int = 0
    speakers: str = ""  # semicolon-separated
    titles: str = ""  # semicolon-separated
    sessions: str = ""  # semicolon-separated


@dataclass
class AliasMap:
    """User-editable alias mapping for company normalization."""

    aliases: dict[str, str] = field(default_factory=lambda: {
        "Meta": "Meta Platforms",
        "Google": "Alphabet",
        "FB": "Meta Platforms",
        "MSFT": "Microsoft",
        "MS": "Microsoft",
        "AWS": "Amazon Web Services",
    })
