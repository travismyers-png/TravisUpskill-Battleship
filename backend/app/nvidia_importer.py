"""NVIDIA GTC Session Catalog importer.

Primary: Fetch structured JSON from the catalog API endpoint.
Fallback: Use headless Selenium to intercept network calls.
"""

from __future__ import annotations

import json
import logging
import re
from datetime import datetime
from typing import Any, Optional
from urllib.parse import urljoin

import httpx

from .models import SpeakerRecord
from .normalizer import normalize_company

logger = logging.getLogger(__name__)

# Known NVIDIA GTC API endpoints to try
GTC_API_URLS = [
    "https://events.rainfocus.com/api/search",
    "https://register.nvidia.com/flow/nvidia/gtc25/sessioncatalog/api/search",
]

GTC_CATALOG_URL = "https://www.nvidia.com/gtc/session-catalog/"

# Default headers mimicking a browser request
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Origin": "https://www.nvidia.com",
    "Referer": "https://www.nvidia.com/",
}


def _extract_year_from_url(url: str) -> str:
    """Try to extract a year from the URL."""
    # Full 4-digit year
    match = re.search(r"(20\d{2})", url)
    if match:
        return match.group(1)
    # 2-digit shorthand like "gtc25" -> 2025
    match = re.search(r"gtc(\d{2})\b", url, re.IGNORECASE)
    if match:
        return "20" + match.group(1)
    return str(datetime.now().year)


def _parse_sessions_from_json(
    data: dict[str, Any],
    source_url: str,
    alias_map: Optional[dict[str, str]] = None,
) -> list[SpeakerRecord]:
    """Parse session + speaker data from NVIDIA JSON response."""
    records: list[SpeakerRecord] = []
    year = _extract_year_from_url(source_url)

    # The JSON structure may vary; try common patterns
    sessions = []

    # Pattern 1: { "data": [...] } or { "results": [...] }
    if isinstance(data, dict):
        sessions = data.get("data", data.get("results", data.get("sessions", data.get("items", []))))
        if not sessions and "sectionList" in data:
            for section in data.get("sectionList", []):
                sessions.extend(section.get("items", []))
    elif isinstance(data, list):
        sessions = data

    if not sessions:
        logger.warning("No sessions found in JSON response")
        return records

    for session in sessions:
        if not isinstance(session, dict):
            continue

        session_id = str(session.get("sessionId", session.get("id", session.get("scheduleId", ""))))
        session_title = session.get("title", session.get("name", session.get("sessionTitle", "")))
        session_type = session.get("sessionType", session.get("type", session.get("format", "")))
        session_date = session.get("date", session.get("startTime", session.get("sessionDate", "")))

        # Speakers can be in various fields
        speakers = session.get("speakers", session.get("speaker", session.get("presenters", [])))

        if isinstance(speakers, dict):
            speakers = [speakers]
        elif isinstance(speakers, str):
            # Sometimes speakers is just a name string
            speakers = [{"fullName": speakers}]

        if not speakers:
            # Some formats have speaker info directly on the session
            speaker_name = session.get("speakerName", session.get("presenterName", ""))
            company = session.get("companyName", session.get("company", session.get("organization", "")))
            title = session.get("jobTitle", session.get("speakerTitle", ""))
            if speaker_name or company:
                speakers = [{
                    "fullName": speaker_name,
                    "companyName": company,
                    "jobTitle": title,
                }]

        for speaker in speakers:
            if not isinstance(speaker, dict):
                continue

            speaker_name = speaker.get("fullName", speaker.get("name", ""))
            if not speaker_name:
                first = speaker.get("firstName", "")
                last = speaker.get("lastName", "")
                speaker_name = f"{first} {last}".strip()

            company_raw = speaker.get("companyName", speaker.get("company", speaker.get("organization", "")))
            speaker_title = speaker.get("jobTitle", speaker.get("title", speaker.get("role", "")))

            company_norm = normalize_company(company_raw, alias_map)

            records.append(SpeakerRecord(
                company_normalized=company_norm,
                speaker_name=speaker_name,
                company_raw=company_raw,
                speaker_title=speaker_title,
                conference_name="NVIDIA GTC",
                conference_year=year,
                session_title=session_title,
                session_id=session_id,
                session_type=session_type,
                session_date=str(session_date) if session_date else "",
                source_url=source_url,
                confidence_score=1.0 if (speaker_name and company_raw) else 0.5,
            ))

    return records


async def fetch_nvidia_json(
    url: str,
    alias_map: Optional[dict[str, str]] = None,
) -> list[SpeakerRecord]:
    """Fetch session data from NVIDIA GTC JSON endpoint with pagination.

    Tries multiple known API patterns to find session data.
    """
    all_records: list[SpeakerRecord] = []

    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        # Try direct JSON URL first
        json_url = url.rstrip("/") + ".json" if not url.endswith(".json") else url

        for api_url in [json_url] + GTC_API_URLS:
            try:
                logger.info(f"Trying API URL: {api_url}")

                # Try with pagination
                page = 1
                page_size = 100
                total_pages = 1

                while page <= total_pages:
                    params = {
                        "page": page,
                        "pageSize": page_size,
                        "size": page_size,
                        "from": (page - 1) * page_size,
                    }

                    resp = await client.get(
                        api_url,
                        headers=DEFAULT_HEADERS,
                        params=params,
                    )

                    if resp.status_code != 200:
                        # Try POST for some APIs
                        resp = await client.post(
                            api_url,
                            headers={**DEFAULT_HEADERS, "Content-Type": "application/json"},
                            json=params,
                        )

                    if resp.status_code != 200:
                        logger.info(f"API returned {resp.status_code} for {api_url}")
                        break

                    try:
                        data = resp.json()
                    except Exception:
                        logger.info(f"Non-JSON response from {api_url}")
                        break

                    records = _parse_sessions_from_json(data, url, alias_map)
                    if not records:
                        break

                    all_records.extend(records)

                    # Check pagination
                    if isinstance(data, dict):
                        total_pages = data.get("totalPages", data.get("total_pages", 1))
                        total_results = data.get("totalResults", data.get("total", 0))
                        if total_results and total_pages <= 1:
                            total_pages = max(1, (total_results + page_size - 1) // page_size)

                    page += 1

                if all_records:
                    logger.info(f"Successfully fetched {len(all_records)} records from {api_url}")
                    return all_records

            except Exception as e:
                logger.warning(f"Failed to fetch from {api_url}: {e}")
                continue

    return all_records


def fetch_nvidia_with_selenium(
    url: str,
    alias_map: Optional[dict[str, str]] = None,
) -> list[SpeakerRecord]:
    """Fallback: Use headless Selenium to load the page and intercept API calls."""
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        import time
    except ImportError:
        logger.error("Selenium not installed. Cannot use browser fallback.")
        return []

    records: list[SpeakerRecord] = []

    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")

    # Enable performance logging to capture network requests
    chrome_options.set_capability("goog:loggingPrefs", {"performance": "ALL"})

    driver = None
    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.get(url)

        # Wait for page to load and make API calls
        time.sleep(10)

        # Extract network logs for JSON API calls
        logs = driver.get_log("performance")
        api_responses: list[dict] = []

        for log_entry in logs:
            try:
                log_data = json.loads(log_entry["message"])
                message = log_data.get("message", {})
                method = message.get("method", "")

                if method == "Network.responseReceived":
                    resp_url = message.get("params", {}).get("response", {}).get("url", "")
                    mime = message.get("params", {}).get("response", {}).get("mimeType", "")

                    if "json" in mime or "api" in resp_url.lower() or "search" in resp_url.lower():
                        request_id = message.get("params", {}).get("requestId", "")
                        if request_id:
                            try:
                                body = driver.execute_cdp_cmd(
                                    "Network.getResponseBody",
                                    {"requestId": request_id},
                                )
                                if body and body.get("body"):
                                    data = json.loads(body["body"])
                                    api_responses.append(data)
                            except Exception:
                                pass
            except Exception:
                continue

        # Parse any captured API responses
        for data in api_responses:
            parsed = _parse_sessions_from_json(data, url, alias_map)
            records.extend(parsed)

        # If no API responses captured, try scraping the rendered DOM
        if not records:
            logger.info("No API responses captured, attempting DOM scraping")
            try:
                # Wait for session cards to appear
                WebDriverWait(driver, 15).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[class*='session'], [class*='card'], [class*='speaker']"))
                )

                # Try to extract from page source
                page_source = driver.page_source

                # Look for embedded JSON data
                json_patterns = [
                    r'window\.__INITIAL_STATE__\s*=\s*({.*?});',
                    r'window\.__DATA__\s*=\s*({.*?});',
                    r'<script[^>]*type="application/json"[^>]*>(.*?)</script>',
                ]
                for pattern in json_patterns:
                    matches = re.findall(pattern, page_source, re.DOTALL)
                    for match in matches:
                        try:
                            data = json.loads(match)
                            parsed = _parse_sessions_from_json(data, url, alias_map)
                            records.extend(parsed)
                        except Exception:
                            continue

            except Exception as e:
                logger.warning(f"DOM scraping failed: {e}")

    except Exception as e:
        logger.error(f"Selenium fallback failed: {e}")
    finally:
        if driver:
            try:
                driver.quit()
            except Exception:
                pass

    return records


async def import_nvidia_gtc(
    url: str,
    alias_map: Optional[dict[str, str]] = None,
) -> list[SpeakerRecord]:
    """Import speaker data from NVIDIA GTC catalog.

    1. Try JSON endpoint (primary)
    2. Fall back to Selenium headless browser
    """
    # Primary: JSON fetch
    records = await fetch_nvidia_json(url, alias_map)

    if records:
        logger.info(f"JSON fetch returned {len(records)} records")
        return records

    # Fallback: Selenium
    logger.info("JSON fetch returned no results, trying Selenium fallback")
    records = fetch_nvidia_with_selenium(url, alias_map)

    if records:
        logger.info(f"Selenium fallback returned {len(records)} records")

    return records
