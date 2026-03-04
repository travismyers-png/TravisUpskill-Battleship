"""Company name normalization and speaker deduplication."""

from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher
from typing import Optional

from .models import SpeakerRecord, AliasMap

# Common corporate suffixes to strip
CORPORATE_SUFFIXES = [
    r"\bInc\.?$",
    r"\bIncorporated$",
    r"\bLLC$",
    r"\bL\.L\.C\.?$",
    r"\bLtd\.?$",
    r"\bLimited$",
    r"\bGmbH$",
    r"\bCorp\.?$",
    r"\bCorporation$",
    r"\bCo\.?$",
    r"\bCompany$",
    r"\bPLC$",
    r"\bP\.?L\.?C\.?$",
    r"\bAG$",
    r"\bS\.?A\.?$",
    r"\bS\.?A\.?S\.?$",
    r"\bS\.?r\.?l\.?$",
    r"\bB\.?V\.?$",
    r"\bN\.?V\.?$",
    r"\bPty\.?$",
    r"\bLP$",
    r"\bL\.P\.?$",
    r"\bLLP$",
    r"\bL\.L\.P\.?$",
    r"\bKG$",
    r"\bSE$",
    r"&\s*Co\.?$",
]

SUFFIX_PATTERN = re.compile(
    "|".join(f"({s})" for s in CORPORATE_SUFFIXES),
    re.IGNORECASE,
)


def normalize_company(name: str, alias_map: Optional[dict[str, str]] = None) -> str:
    """Normalize a company name for grouping.

    Steps:
    1. Strip whitespace, normalize unicode
    2. Apply user alias map
    3. Remove corporate suffixes
    4. Collapse whitespace, title-case
    """
    if not name:
        return ""

    # Normalize unicode
    text = unicodedata.normalize("NFC", name.strip())

    # Apply alias map first (exact match on stripped input)
    if alias_map:
        for alias, canonical in alias_map.items():
            if text.lower() == alias.lower():
                text = canonical
                break

    # Remove corporate suffixes (iteratively)
    prev = ""
    while prev != text:
        prev = text
        text = SUFFIX_PATTERN.sub("", text).strip()

    # Remove trailing commas, periods, dashes
    text = re.sub(r"[,.\-]+$", "", text).strip()

    # Collapse whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text


def normalize_speaker_name(name: str) -> str:
    """Normalize a speaker name for dedup comparison."""
    if not name:
        return ""
    text = unicodedata.normalize("NFC", name.strip())
    # Collapse whitespace, lowercase for comparison
    text = re.sub(r"\s+", " ", text).strip()
    return text


def fuzzy_match(a: str, b: str, threshold: float = 0.85) -> bool:
    """Return True if two strings are a fuzzy match above threshold."""
    if not a or not b:
        return False
    return SequenceMatcher(None, a.lower(), b.lower()).ratio() >= threshold


def deduplicate_speakers(
    records: list[SpeakerRecord],
    threshold: float = 0.85,
) -> list[SpeakerRecord]:
    """Deduplicate speaker records using fuzzy matching on name + company.

    When duplicates are found, sessions are aggregated into the first occurrence.
    """
    if not records:
        return []

    deduped: list[SpeakerRecord] = []
    seen_keys: list[tuple[str, str]] = []  # (normalized_name, normalized_company)

    for record in records:
        norm_name = normalize_speaker_name(record.speaker_name).lower()
        norm_company = record.company_normalized.lower()
        key = (norm_name, norm_company)

        is_dup = False
        for i, (existing_name, existing_company) in enumerate(seen_keys):
            name_match = fuzzy_match(norm_name, existing_name, threshold)
            company_match = fuzzy_match(norm_company, existing_company, threshold)
            if name_match and company_match:
                # Aggregate session info into existing record
                existing = deduped[i]
                if record.session_title and record.session_title not in existing.session_title:
                    existing.session_title += (
                        f"; {record.session_title}" if existing.session_title else record.session_title
                    )
                if record.session_id and record.session_id not in existing.session_id:
                    existing.session_id += (
                        f"; {record.session_id}" if existing.session_id else record.session_id
                    )
                is_dup = True
                break

        if not is_dup:
            deduped.append(record)
            seen_keys.append(key)

    return deduped


def aggregate_by_company(records: list[SpeakerRecord]) -> list[dict]:
    """Aggregate speaker records into one row per company."""
    company_map: dict[str, dict] = {}

    for record in records:
        key = record.company_normalized or record.company_raw or "Unknown"
        if key not in company_map:
            company_map[key] = {
                "company_normalized": key,
                "speakers": set(),
                "titles": set(),
                "sessions": set(),
            }
        if record.speaker_name:
            company_map[key]["speakers"].add(record.speaker_name)
        if record.speaker_title:
            company_map[key]["titles"].add(record.speaker_title)
        if record.session_title:
            company_map[key]["sessions"].add(record.session_title)

    rows = []
    for company, data in sorted(company_map.items()):
        rows.append({
            "company_normalized": data["company_normalized"],
            "speaker_count": len(data["speakers"]),
            "speakers": "; ".join(sorted(data["speakers"])),
            "titles": "; ".join(sorted(data["titles"])),
            "sessions": "; ".join(sorted(data["sessions"])),
        })
    return rows
