"""Tests for company normalization."""

import pytest

from app.normalizer import (
    normalize_company,
    normalize_speaker_name,
    fuzzy_match,
    deduplicate_speakers,
    aggregate_by_company,
)
from app.models import SpeakerRecord


class TestNormalizeCompany:
    def test_strip_inc(self):
        assert normalize_company("NVIDIA Inc.") == "NVIDIA"
        assert normalize_company("NVIDIA Inc") == "NVIDIA"

    def test_strip_llc(self):
        assert normalize_company("Acme LLC") == "Acme"

    def test_strip_ltd(self):
        assert normalize_company("Boston Dynamics Ltd.") == "Boston Dynamics"
        assert normalize_company("Boston Dynamics Limited") == "Boston Dynamics"

    def test_strip_gmbh(self):
        assert normalize_company("Siemens GmbH") == "Siemens"

    def test_strip_corp(self):
        assert normalize_company("Intel Corporation") == "Intel"
        assert normalize_company("Intel Corp.") == "Intel"
        assert normalize_company("Intel Corp") == "Intel"

    def test_strip_plc(self):
        assert normalize_company("BP PLC") == "BP"

    def test_strip_multiple_suffixes(self):
        assert normalize_company("Acme Co. Inc.") == "Acme"

    def test_whitespace_collapse(self):
        assert normalize_company("  NVIDIA   Corp  ") == "NVIDIA"

    def test_trailing_punctuation(self):
        assert normalize_company("NVIDIA,") == "NVIDIA"
        assert normalize_company("NVIDIA.") == "NVIDIA"

    def test_empty_string(self):
        assert normalize_company("") == ""

    def test_alias_map(self):
        aliases = {"FB": "Meta Platforms", "Google": "Alphabet"}
        assert normalize_company("FB", aliases) == "Meta Platforms"
        assert normalize_company("Google", aliases) == "Alphabet"
        assert normalize_company("google", aliases) == "Alphabet"

    def test_no_suffix(self):
        assert normalize_company("OpenAI") == "OpenAI"

    def test_unicode_normalization(self):
        # Test that unicode names are handled
        assert normalize_company("Büro GmbH") == "Büro"

    def test_strip_ag(self):
        assert normalize_company("SAP AG") == "SAP"

    def test_strip_sa(self):
        assert normalize_company("Total SA") == "Total"

    def test_strip_and_co(self):
        assert normalize_company("McKinsey & Co.") == "McKinsey"
        assert normalize_company("McKinsey & Co") == "McKinsey"


class TestNormalizeSpeakerName:
    def test_basic(self):
        assert normalize_speaker_name("  Jane  Doe  ") == "Jane Doe"

    def test_empty(self):
        assert normalize_speaker_name("") == ""

    def test_unicode(self):
        result = normalize_speaker_name("José García")
        assert "Jos" in result


class TestFuzzyMatch:
    def test_exact_match(self):
        assert fuzzy_match("John Smith", "John Smith") is True

    def test_close_match(self):
        assert fuzzy_match("John Smith", "John Smth") is True

    def test_no_match(self):
        assert fuzzy_match("John Smith", "Jane Doe") is False

    def test_case_insensitive(self):
        assert fuzzy_match("NVIDIA", "nvidia") is True

    def test_empty_strings(self):
        assert fuzzy_match("", "") is False
        assert fuzzy_match("test", "") is False


class TestDeduplicateSpeakers:
    def test_exact_duplicates(self):
        records = [
            SpeakerRecord(speaker_name="Jane Doe", company_normalized="nvidia", session_title="Talk 1", session_id="S1"),
            SpeakerRecord(speaker_name="Jane Doe", company_normalized="nvidia", session_title="Talk 2", session_id="S2"),
        ]
        result = deduplicate_speakers(records)
        assert len(result) == 1
        assert "Talk 1" in result[0].session_title
        assert "Talk 2" in result[0].session_title
        assert "S1" in result[0].session_id
        assert "S2" in result[0].session_id

    def test_fuzzy_name_duplicates(self):
        records = [
            SpeakerRecord(speaker_name="John Smith", company_normalized="google", session_title="Talk A"),
            SpeakerRecord(speaker_name="John Smth", company_normalized="google", session_title="Talk B"),
        ]
        result = deduplicate_speakers(records)
        assert len(result) == 1

    def test_different_companies_not_deduped(self):
        records = [
            SpeakerRecord(speaker_name="Jane Doe", company_normalized="nvidia"),
            SpeakerRecord(speaker_name="Jane Doe", company_normalized="amd"),
        ]
        result = deduplicate_speakers(records)
        assert len(result) == 2

    def test_empty_list(self):
        assert deduplicate_speakers([]) == []

    def test_single_record(self):
        records = [SpeakerRecord(speaker_name="Alice", company_normalized="test")]
        result = deduplicate_speakers(records)
        assert len(result) == 1


class TestAggregateByCompany:
    def test_basic_aggregation(self):
        records = [
            SpeakerRecord(speaker_name="Alice", company_normalized="NVIDIA", speaker_title="VP", session_title="Talk 1"),
            SpeakerRecord(speaker_name="Bob", company_normalized="NVIDIA", speaker_title="CTO", session_title="Talk 2"),
            SpeakerRecord(speaker_name="Charlie", company_normalized="Google", speaker_title="Eng", session_title="Talk 3"),
        ]
        rows = aggregate_by_company(records)
        assert len(rows) == 2

        # Find NVIDIA row (sorted alphabetically, Google < NVIDIA)
        google_row = rows[0]
        nvidia_row = rows[1]

        assert nvidia_row["company_normalized"] == "NVIDIA"
        assert nvidia_row["speaker_count"] == 2
        assert "Alice" in nvidia_row["speakers"]
        assert "Bob" in nvidia_row["speakers"]

        assert google_row["company_normalized"] == "Google"
        assert google_row["speaker_count"] == 1

    def test_empty_records(self):
        rows = aggregate_by_company([])
        assert rows == []
