"""Generic importers for CSV, XLSX, TXT, and raw text."""

from __future__ import annotations

import csv
import io
import logging
import re
from typing import Optional

from .models import SpeakerRecord
from .normalizer import normalize_company

logger = logging.getLogger(__name__)

# Common column name mappings
COLUMN_ALIASES = {
    "company": ["company", "company_name", "companyname", "organization", "org", "employer"],
    "speaker": ["speaker", "speaker_name", "speakername", "name", "fullname", "full_name", "presenter"],
    "title": ["title", "job_title", "jobtitle", "speaker_title", "role", "position"],
    "session": ["session", "session_title", "sessiontitle", "talk", "talk_title", "presentation"],
    "session_id": ["session_id", "sessionid", "id"],
    "session_type": ["session_type", "sessiontype", "type", "format", "track"],
    "conference": ["conference", "event", "conference_name"],
    "year": ["year", "conference_year"],
    "date": ["date", "session_date", "start_date"],
}


def _match_column(header: str) -> Optional[str]:
    """Match a CSV header to a known field."""
    h = header.strip().lower().replace(" ", "_").replace("-", "_")
    for field, aliases in COLUMN_ALIASES.items():
        if h in aliases:
            return field
    return None


def import_csv_text(
    text: str,
    source_name: str = "uploaded file",
    alias_map: Optional[dict[str, str]] = None,
) -> list[SpeakerRecord]:
    """Parse CSV text into speaker records."""
    records: list[SpeakerRecord] = []

    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        return records

    # Map CSV columns to our fields
    field_map: dict[str, str] = {}
    for col in reader.fieldnames:
        matched = _match_column(col)
        if matched:
            field_map[matched] = col

    for row in reader:
        company_raw = row.get(field_map.get("company", ""), "").strip()
        speaker_name = row.get(field_map.get("speaker", ""), "").strip()

        if not speaker_name and not company_raw:
            continue

        company_norm = normalize_company(company_raw, alias_map)

        records.append(SpeakerRecord(
            company_normalized=company_norm,
            speaker_name=speaker_name,
            company_raw=company_raw,
            speaker_title=row.get(field_map.get("title", ""), "").strip(),
            conference_name=row.get(field_map.get("conference", ""), "").strip(),
            conference_year=row.get(field_map.get("year", ""), "").strip(),
            session_title=row.get(field_map.get("session", ""), "").strip(),
            session_id=row.get(field_map.get("session_id", ""), "").strip(),
            session_type=row.get(field_map.get("session_type", ""), "").strip(),
            session_date=row.get(field_map.get("date", ""), "").strip(),
            source_url=source_name,
            confidence_score=1.0 if (speaker_name and company_raw) else 0.5,
        ))

    return records


def import_xlsx_bytes(
    data: bytes,
    source_name: str = "uploaded file",
    alias_map: Optional[dict[str, str]] = None,
) -> list[SpeakerRecord]:
    """Parse XLSX bytes into speaker records."""
    try:
        import openpyxl
    except ImportError:
        logger.error("openpyxl not installed; cannot parse XLSX files")
        return []

    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True)
    ws = wb.active
    if ws is None:
        return []

    rows = list(ws.iter_rows(values_only=True))
    if len(rows) < 2:
        return []

    # Convert to CSV-like text
    headers = [str(cell) if cell else "" for cell in rows[0]]
    lines = [",".join(headers)]
    for row in rows[1:]:
        vals = []
        for cell in row:
            v = str(cell) if cell is not None else ""
            # Escape commas/quotes
            if "," in v or '"' in v:
                v = '"' + v.replace('"', '""') + '"'
            vals.append(v)
        lines.append(",".join(vals))

    csv_text = "\n".join(lines)
    return import_csv_text(csv_text, source_name, alias_map)


def import_raw_text(
    text: str,
    source_name: str = "pasted text",
    alias_map: Optional[dict[str, str]] = None,
) -> list[SpeakerRecord]:
    """Parse unstructured text, extracting speaker-company pairs.

    Tries several heuristics:
    1. TSV/CSV detection
    2. "Name - Title, Company" pattern
    3. "Name (Company)" pattern
    4. Line-by-line with common patterns
    """
    records: list[SpeakerRecord] = []
    lines = text.strip().splitlines()

    if not lines:
        return records

    # Check if it's actually CSV/TSV
    first_line = lines[0]
    if "\t" in first_line or (first_line.count(",") >= 1 and len(lines) > 1):
        delimiter = "\t" if "\t" in first_line else ","
        # Treat as CSV
        csv_text = text if delimiter == "," else text.replace("\t", ",")
        csv_records = import_csv_text(csv_text, source_name, alias_map)
        if csv_records:
            return csv_records

    # Pattern matching for common speaker listing formats
    patterns = [
        # "Name - Title, Company" or "Name, Title, Company"
        re.compile(r"^(.+?)\s*[-–—]\s*(.+?),\s*(.+)$"),
        # "Name (Company)"
        re.compile(r"^(.+?)\s*\(([^)]+)\)"),
        # "Name | Company" or "Name | Title | Company"
        re.compile(r"^(.+?)\s*\|\s*(.+?)(?:\s*\|\s*(.+))?$"),
    ]

    for line in lines:
        line = line.strip()
        if not line:
            continue

        matched = False

        # Pattern 1: Name - Title, Company
        m = patterns[0].match(line)
        if m:
            name, title, company = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
            records.append(SpeakerRecord(
                company_normalized=normalize_company(company, alias_map),
                speaker_name=name,
                company_raw=company,
                speaker_title=title,
                source_url=source_name,
                confidence_score=0.8,
            ))
            matched = True
            continue

        # Pattern 2: Name (Company)
        m = patterns[1].match(line)
        if m:
            name, company = m.group(1).strip(), m.group(2).strip()
            records.append(SpeakerRecord(
                company_normalized=normalize_company(company, alias_map),
                speaker_name=name,
                company_raw=company,
                source_url=source_name,
                confidence_score=0.7,
            ))
            matched = True
            continue

        # Pattern 3: Name | Title | Company or Name | Company
        m = patterns[2].match(line)
        if m:
            name = m.group(1).strip()
            if m.group(3):
                title, company = m.group(2).strip(), m.group(3).strip()
            else:
                title, company = "", m.group(2).strip()
            records.append(SpeakerRecord(
                company_normalized=normalize_company(company, alias_map),
                speaker_name=name,
                company_raw=company,
                speaker_title=title,
                source_url=source_name,
                confidence_score=0.6,
            ))
            matched = True
            continue

        # Fallback: just use the whole line as a speaker name
        if not matched and len(line) < 200:
            records.append(SpeakerRecord(
                speaker_name=line,
                source_url=source_name,
                confidence_score=0.3,
            ))

    return records
