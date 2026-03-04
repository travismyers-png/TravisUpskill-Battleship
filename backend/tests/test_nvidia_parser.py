"""Tests for NVIDIA GTC JSON parsing."""

import pytest

from app.nvidia_importer import _parse_sessions_from_json, _extract_year_from_url


class TestExtractYear:
    def test_year_in_url(self):
        assert _extract_year_from_url("https://nvidia.com/gtc/2025/sessions") == "2025"

    def test_year_gtc25(self):
        assert _extract_year_from_url("https://nvidia.com/gtc25/session-catalog") == "2025"

    def test_no_year(self):
        # Falls back to current year
        result = _extract_year_from_url("https://nvidia.com/gtc/session-catalog")
        assert len(result) == 4
        assert result.isdigit()


class TestParseSessionsFromJson:
    def test_basic_session_with_speakers(self):
        data = {
            "data": [
                {
                    "sessionId": "S001",
                    "title": "Building AI at Scale",
                    "sessionType": "Talk",
                    "speakers": [
                        {
                            "fullName": "Jane Doe",
                            "companyName": "NVIDIA Corp.",
                            "jobTitle": "VP of Engineering",
                        },
                        {
                            "fullName": "John Smith",
                            "companyName": "Google LLC",
                            "jobTitle": "Senior Engineer",
                        },
                    ],
                }
            ]
        }
        records = _parse_sessions_from_json(data, "https://nvidia.com/gtc/2025/sessions")
        assert len(records) == 2
        assert records[0].speaker_name == "Jane Doe"
        assert records[0].company_raw == "NVIDIA Corp."
        assert records[0].company_normalized == "NVIDIA"
        assert records[0].session_title == "Building AI at Scale"
        assert records[0].session_id == "S001"
        assert records[0].conference_name == "NVIDIA GTC"
        assert records[1].speaker_name == "John Smith"
        assert records[1].company_normalized == "Google"

    def test_results_key(self):
        data = {
            "results": [
                {
                    "id": "R001",
                    "title": "Generative AI Workshop",
                    "speakers": [
                        {"fullName": "Alice Brown", "companyName": "Meta Platforms Inc", "jobTitle": "Researcher"}
                    ],
                }
            ]
        }
        records = _parse_sessions_from_json(data, "https://nvidia.com/gtc/2024/sessions")
        assert len(records) == 1
        assert records[0].speaker_name == "Alice Brown"
        assert records[0].company_normalized == "Meta Platforms"
        assert records[0].conference_year == "2024"

    def test_speaker_as_dict(self):
        data = {
            "data": [
                {
                    "sessionId": "S002",
                    "title": "GPU Optimization",
                    "speakers": {
                        "fullName": "Bob Lee",
                        "companyName": "AMD",
                        "jobTitle": "CTO",
                    },
                }
            ]
        }
        records = _parse_sessions_from_json(data, "https://nvidia.com/gtc/sessions")
        assert len(records) == 1
        assert records[0].speaker_name == "Bob Lee"
        assert records[0].company_raw == "AMD"

    def test_speaker_name_parts(self):
        data = {
            "data": [
                {
                    "sessionId": "S003",
                    "title": "Deep Learning 101",
                    "speakers": [
                        {"firstName": "Eve", "lastName": "Wilson", "companyName": "OpenAI"},
                    ],
                }
            ]
        }
        records = _parse_sessions_from_json(data, "https://nvidia.com/gtc/sessions")
        assert len(records) == 1
        assert records[0].speaker_name == "Eve Wilson"

    def test_session_level_speaker_info(self):
        data = {
            "data": [
                {
                    "sessionId": "S004",
                    "title": "Autonomous Vehicles",
                    "speakerName": "Charlie Davis",
                    "companyName": "Tesla Inc.",
                    "jobTitle": "Lead Engineer",
                }
            ]
        }
        records = _parse_sessions_from_json(data, "https://nvidia.com/gtc/sessions")
        assert len(records) == 1
        assert records[0].speaker_name == "Charlie Davis"
        assert records[0].company_normalized == "Tesla"

    def test_empty_data(self):
        records = _parse_sessions_from_json({}, "https://nvidia.com/gtc/sessions")
        assert records == []

    def test_empty_sessions_list(self):
        records = _parse_sessions_from_json({"data": []}, "https://nvidia.com/gtc/sessions")
        assert records == []

    def test_confidence_score(self):
        data = {
            "data": [
                {
                    "sessionId": "S005",
                    "title": "Quantum Computing",
                    "speakers": [
                        {"fullName": "Test User", "companyName": "Test Corp"},
                    ],
                },
                {
                    "sessionId": "S006",
                    "title": "Unknown Session",
                    "speakers": [
                        {"fullName": "", "companyName": ""},
                    ],
                },
            ]
        }
        records = _parse_sessions_from_json(data, "https://nvidia.com/gtc/sessions")
        # First has both name and company -> 1.0
        assert records[0].confidence_score == 1.0
        # Second is missing both -> 0.5
        assert records[1].confidence_score == 0.5

    def test_section_list_format(self):
        data = {
            "sectionList": [
                {
                    "items": [
                        {
                            "sessionId": "S007",
                            "title": "Robotics Panel",
                            "speakers": [
                                {"fullName": "Diana Prince", "companyName": "Boston Dynamics Ltd."},
                            ],
                        }
                    ]
                }
            ]
        }
        records = _parse_sessions_from_json(data, "https://nvidia.com/gtc/sessions")
        assert len(records) == 1
        assert records[0].company_normalized == "Boston Dynamics"

    def test_alias_map_applied(self):
        data = {
            "data": [
                {
                    "sessionId": "S008",
                    "title": "Social AI",
                    "speakers": [
                        {"fullName": "Test User", "companyName": "FB"},
                    ],
                }
            ]
        }
        aliases = {"FB": "Meta Platforms"}
        records = _parse_sessions_from_json(data, "https://nvidia.com/gtc/sessions", aliases)
        assert records[0].company_normalized == "Meta Platforms"

    def test_list_format(self):
        data = [
            {
                "sessionId": "S009",
                "title": "Edge Computing",
                "speakers": [
                    {"fullName": "Frank Ocean", "companyName": "Intel Corporation"},
                ],
            }
        ]
        records = _parse_sessions_from_json(data, "https://nvidia.com/gtc/sessions")
        assert len(records) == 1
        assert records[0].company_normalized == "Intel"
