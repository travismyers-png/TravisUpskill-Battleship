# Conference Speaker CSV Tool

A web app that turns conference speaker/session catalogs into organized CSVs grouped by speaker company — perfect for speeding up outreach.

**First-class support for [NVIDIA GTC Session Catalog](https://www.nvidia.com/gtc/session-catalog/)** with generic import for CSV, XLSX, TXT, and pasted text.

---

## Features

- **URL Import** — Paste NVIDIA GTC catalog URLs; the app fetches session + speaker JSON data (with pagination), falling back to headless Selenium if needed
- **File Upload** — Import `.csv`, `.xlsx`, or `.txt` files with automatic column mapping
- **Text Paste** — Paste unstructured speaker listings; the app detects common formats (e.g., `Name - Title, Company`)
- **Preview Table** — View all extracted records with inline editing (double-click any cell)
- **Filters** — Filter by company, conference, or confidence threshold; toggle deduplication
- **Company Normalization** — Automatically strips corporate suffixes (Inc, LLC, Ltd, GmbH, etc.) and applies user-editable alias map
- **Speaker Dedup** — Fuzzy matching on speaker name + company to merge duplicates; sessions are aggregated
- **CSV Export** — Download "one row per speaker" or "one row per company (aggregated)" CSV

## Quick Start

### Option 1: Docker (recommended)

```bash
docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs

### Option 2: Manual

**Backend:**

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs

## Usage

1. Open http://localhost:3000
2. Choose an import method:
   - **URL tab**: Paste `https://www.nvidia.com/gtc/session-catalog/` and click Import
   - **Upload tab**: Drop a CSV/XLSX/TXT file
   - **Text tab**: Paste speaker listings
3. Review the preview table — double-click any cell to edit
4. Use filters to narrow results by company, conference, or confidence
5. Click **Edit Company Aliases** to customize normalization (e.g., map "FB" → "Meta Platforms")
6. Download CSVs:
   - **Speakers CSV** — One row per speaker (deduped by default)
   - **Companies CSV** — One row per company with aggregated speakers, titles, and sessions

## Data Model

| Column | Description |
|--------|-------------|
| `company_normalized` | Cleaned company name (required) |
| `speaker_name` | Speaker full name (required) |
| `company_raw` | Original company name |
| `speaker_title` | Job title |
| `conference_name` | Conference/event name |
| `conference_year` | Year of the conference |
| `session_title` | Session/talk title |
| `session_id` | Session identifier |
| `session_type` | Session format (talk, workshop, etc.) |
| `session_date` | Date of the session |
| `source_url` | Source URL for traceability |
| `confidence_score` | 0.0–1.0 confidence in extraction |

## NVIDIA GTC Ingestion

The app handles the JS-rendered NVIDIA GTC catalog by:

1. **Primary**: Fetching JSON from known API endpoints with pagination support
2. **Fallback**: Using headless Selenium/Chrome to load the page, intercept network requests, and extract session JSON

Speaker fields parsed: `fullName`, `companyName`, `jobTitle` from each session's `speakers[]` array.

## Running Tests

```bash
cd backend
pip install -r requirements.txt
pytest tests/ -v
```

## Sample Data

See the `sample_data/` directory for:

- `sample_nvidia_response.json` — Example NVIDIA GTC API response
- `sample_input.csv` — Example CSV input
- `sample_output_speakers.csv` — Expected speakers CSV output
- `sample_output_companies.csv` — Expected companies CSV output

## Tech Stack

- **Backend**: Python 3.12 + FastAPI + httpx + Selenium (headless Chrome)
- **Frontend**: React 18 + TypeScript + Vite
- **Containerization**: Docker + docker-compose

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/import/url` | Import from URLs |
| POST | `/api/import/file` | Import from uploaded file |
| POST | `/api/import/text` | Import from pasted text |
| GET | `/api/records` | Get records with filters |
| PUT | `/api/records/{index}` | Edit a record field |
| GET | `/api/export/speakers` | Download speakers CSV |
| GET | `/api/export/companies` | Download companies CSV |
| GET | `/api/aliases` | Get alias map |
| PUT | `/api/aliases` | Update alias map |
| POST | `/api/renormalize` | Re-normalize all records |
