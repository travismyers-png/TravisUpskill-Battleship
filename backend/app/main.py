"""FastAPI application for Conference Speaker CSV tool."""

from __future__ import annotations

import logging
from typing import Optional

from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

from .models import SpeakerRecord, AliasMap
from .normalizer import normalize_company, deduplicate_speakers, aggregate_by_company
from .nvidia_importer import import_nvidia_gtc
from .generic_importer import import_csv_text, import_xlsx_bytes, import_raw_text
from .exporter import export_speakers_csv, export_companies_csv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Conference Speaker CSV Tool",
    description="Turn conference speaker/session catalogs into CSVs grouped by company.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store for current session
_current_records: list[SpeakerRecord] = []
_alias_map = AliasMap()


class URLImportRequest(BaseModel):
    urls: list[str]
    alias_overrides: Optional[dict[str, str]] = None


class TextImportRequest(BaseModel):
    text: str
    alias_overrides: Optional[dict[str, str]] = None


class RecordUpdate(BaseModel):
    index: int
    field: str
    value: str


class AliasUpdateRequest(BaseModel):
    aliases: dict[str, str]


class FilterParams(BaseModel):
    company: Optional[str] = None
    conference: Optional[str] = None
    min_confidence: Optional[float] = None


def _get_alias_dict(overrides: Optional[dict[str, str]] = None) -> dict[str, str]:
    aliases = dict(_alias_map.aliases)
    if overrides:
        aliases.update(overrides)
    return aliases


def _apply_filters(
    records: list[SpeakerRecord],
    company: Optional[str] = None,
    conference: Optional[str] = None,
    min_confidence: Optional[float] = None,
) -> list[SpeakerRecord]:
    filtered = records
    if company:
        company_lower = company.lower()
        filtered = [
            r for r in filtered
            if company_lower in r.company_normalized.lower()
            or company_lower in r.company_raw.lower()
        ]
    if conference:
        conf_lower = conference.lower()
        filtered = [
            r for r in filtered
            if conf_lower in r.conference_name.lower()
        ]
    if min_confidence is not None:
        filtered = [r for r in filtered if r.confidence_score >= min_confidence]
    return filtered


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.post("/api/import/url")
async def import_from_urls(request: URLImportRequest):
    """Import speaker data from one or more URLs."""
    global _current_records
    aliases = _get_alias_dict(request.alias_overrides)
    all_records: list[SpeakerRecord] = []

    for url in request.urls:
        url = url.strip()
        if not url:
            continue

        # Detect NVIDIA GTC URLs
        if "nvidia.com" in url.lower() or "gtc" in url.lower():
            records = await import_nvidia_gtc(url, aliases)
        else:
            # For other URLs, try to fetch and parse as JSON or text
            try:
                import httpx
                async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
                    resp = await client.get(url)
                    content_type = resp.headers.get("content-type", "")
                    if "json" in content_type:
                        # Try to parse as generic JSON with speakers
                        from .nvidia_importer import _parse_sessions_from_json
                        data = resp.json()
                        records = _parse_sessions_from_json(data, url, aliases)
                    elif "csv" in content_type or url.endswith(".csv"):
                        records = import_csv_text(resp.text, url, aliases)
                    else:
                        records = import_raw_text(resp.text, url, aliases)
            except Exception as e:
                logger.error(f"Failed to fetch URL {url}: {e}")
                records = []

        all_records.extend(records)

    _current_records = all_records
    return {
        "count": len(all_records),
        "records": [r.to_dict() for r in all_records],
    }


@app.post("/api/import/file")
async def import_from_file(
    file: UploadFile = File(...),
    alias_overrides: Optional[str] = Form(None),
):
    """Import speaker data from an uploaded file."""
    global _current_records
    import json

    aliases = _alias_map.aliases
    if alias_overrides:
        try:
            overrides = json.loads(alias_overrides)
            aliases = _get_alias_dict(overrides)
        except Exception:
            pass

    content = await file.read()
    filename = file.filename or ""

    if filename.endswith(".xlsx"):
        records = import_xlsx_bytes(content, filename, aliases)
    elif filename.endswith(".csv"):
        text = content.decode("utf-8", errors="replace")
        records = import_csv_text(text, filename, aliases)
    elif filename.endswith(".txt"):
        text = content.decode("utf-8", errors="replace")
        records = import_raw_text(text, filename, aliases)
    else:
        # Try as text
        try:
            text = content.decode("utf-8", errors="replace")
            records = import_csv_text(text, filename, aliases)
            if not records:
                records = import_raw_text(text, filename, aliases)
        except Exception:
            raise HTTPException(status_code=400, detail=f"Unsupported file format: {filename}")

    _current_records = records
    return {
        "count": len(records),
        "records": [r.to_dict() for r in records],
    }


@app.post("/api/import/text")
async def import_from_text(request: TextImportRequest):
    """Import speaker data from pasted raw text."""
    global _current_records
    aliases = _get_alias_dict(request.alias_overrides)
    records = import_raw_text(request.text, "pasted text", aliases)
    _current_records = records
    return {
        "count": len(records),
        "records": [r.to_dict() for r in records],
    }


@app.get("/api/records")
async def get_records(
    company: Optional[str] = None,
    conference: Optional[str] = None,
    min_confidence: Optional[float] = None,
    deduplicate: bool = False,
):
    """Get current records with optional filtering and dedup."""
    records = list(_current_records)

    if deduplicate:
        records = deduplicate_speakers(records)

    records = _apply_filters(records, company, conference, min_confidence)

    return {
        "count": len(records),
        "records": [r.to_dict() for r in records],
    }


@app.put("/api/records/{index}")
async def update_record(index: int, update: RecordUpdate):
    """Inline-edit a single record field."""
    if index < 0 or index >= len(_current_records):
        raise HTTPException(status_code=404, detail="Record not found")

    record = _current_records[index]
    field = update.field

    if not hasattr(record, field):
        raise HTTPException(status_code=400, detail=f"Unknown field: {field}")

    if field == "confidence_score":
        setattr(record, field, float(update.value))
    else:
        setattr(record, field, update.value)

    # Re-normalize company if company_raw was changed
    if field == "company_raw":
        record.company_normalized = normalize_company(update.value, _alias_map.aliases)

    return {"record": record.to_dict()}


@app.get("/api/export/speakers", response_class=PlainTextResponse)
async def export_speakers(
    company: Optional[str] = None,
    conference: Optional[str] = None,
    min_confidence: Optional[float] = None,
    deduplicate: bool = True,
):
    """Export one-row-per-speaker CSV."""
    records = list(_current_records)
    if deduplicate:
        records = deduplicate_speakers(records)
    records = _apply_filters(records, company, conference, min_confidence)
    csv_text = export_speakers_csv(records)
    return PlainTextResponse(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=speakers.csv"},
    )


@app.get("/api/export/companies", response_class=PlainTextResponse)
async def export_companies(
    company: Optional[str] = None,
    conference: Optional[str] = None,
    min_confidence: Optional[float] = None,
    deduplicate: bool = True,
):
    """Export one-row-per-company CSV."""
    records = list(_current_records)
    if deduplicate:
        records = deduplicate_speakers(records)
    records = _apply_filters(records, company, conference, min_confidence)
    csv_text = export_companies_csv(records)
    return PlainTextResponse(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=companies.csv"},
    )


@app.get("/api/aliases")
async def get_aliases():
    """Get current alias map."""
    return {"aliases": _alias_map.aliases}


@app.put("/api/aliases")
async def update_aliases(request: AliasUpdateRequest):
    """Update the alias map."""
    _alias_map.aliases = request.aliases
    return {"aliases": _alias_map.aliases}


@app.post("/api/renormalize")
async def renormalize():
    """Re-normalize all records using current alias map."""
    for record in _current_records:
        record.company_normalized = normalize_company(
            record.company_raw, _alias_map.aliases
        )
    return {
        "count": len(_current_records),
        "records": [r.to_dict() for r in _current_records],
    }
