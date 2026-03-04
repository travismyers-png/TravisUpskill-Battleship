"""Tests for generic importers."""

import pytest

from app.generic_importer import import_csv_text, import_raw_text


class TestImportCsvText:
    def test_basic_csv(self):
        csv_text = "speaker_name,company_name,job_title\nJane Doe,NVIDIA Inc.,VP\nJohn Smith,Google LLC,Engineer"
        records = import_csv_text(csv_text)
        assert len(records) == 2
        assert records[0].speaker_name == "Jane Doe"
        assert records[0].company_raw == "NVIDIA Inc."
        assert records[0].company_normalized == "NVIDIA"
        assert records[1].speaker_name == "John Smith"

    def test_alternative_headers(self):
        csv_text = "name,organization,role\nAlice,Meta Platforms,Researcher"
        records = import_csv_text(csv_text)
        assert len(records) == 1
        assert records[0].speaker_name == "Alice"
        assert records[0].company_raw == "Meta Platforms"

    def test_empty_csv(self):
        records = import_csv_text("")
        assert records == []

    def test_header_only(self):
        records = import_csv_text("speaker_name,company_name\n")
        assert records == []


class TestImportRawText:
    def test_name_title_company(self):
        text = "Jane Doe - VP of Engineering, NVIDIA"
        records = import_raw_text(text)
        assert len(records) == 1
        assert records[0].speaker_name == "Jane Doe"
        assert records[0].company_raw == "NVIDIA"
        assert records[0].speaker_title == "VP of Engineering"

    def test_name_parentheses_company(self):
        text = "John Smith (Google)"
        records = import_raw_text(text)
        assert len(records) == 1
        assert records[0].speaker_name == "John Smith"
        assert records[0].company_raw == "Google"

    def test_pipe_separated(self):
        text = "Alice | Senior Engineer | Meta"
        records = import_raw_text(text)
        assert len(records) == 1
        assert records[0].speaker_name == "Alice"
        assert records[0].company_raw == "Meta"
        assert records[0].speaker_title == "Senior Engineer"

    def test_pipe_two_fields(self):
        text = "Bob | Amazon"
        records = import_raw_text(text)
        assert len(records) == 1
        assert records[0].speaker_name == "Bob"
        assert records[0].company_raw == "Amazon"

    def test_multiline(self):
        text = """Jane Doe (NVIDIA)
John Smith (Google)
Alice (Meta)"""
        records = import_raw_text(text)
        assert len(records) == 3

    def test_empty_text(self):
        records = import_raw_text("")
        assert records == []

    def test_fallback_to_csv(self):
        text = "speaker,company\nJane,NVIDIA\nJohn,Google"
        records = import_raw_text(text)
        assert len(records) == 2
        assert records[0].speaker_name == "Jane"
