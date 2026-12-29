# Sacramento County Recorder Document Index Scraper

A Python REST API client that queries the Sacramento County Clerk/Recorder public document index (`recordersdocumentindex.saccounty.net`), enriches each search result with full document summaries and paginated party names, and exports structured records to CSV.

> **Archive Notice:** This repository is an archived portfolio project. The Sacramento County Recorder `SearchServiceAPI` endpoints, required authentication headers, and query parameters may have changed since the script was originally written.

## Features & Workflow

- **Paginated Search Query:** Queries `SearchServiceAPI/api/Search/GetSearchResults` by filing code and recorded date range, calculating page offsets automatically from `ResultCount`.
- **Document Detail Enrichment:** Fetches detailed metadata (`DocumentNumber`, `DocumentDate`, `FilingCodeName`, `Description`, `Source`) for each record via `GetDocumentDetails/{ID}`.
- **Party Name Expansion:** Calls `GetNamesForPagination/{ID}/1/1000` to capture all associated grantor/grantee names into dynamic `NameTypeDesc_N` / `Fullname_N` columns.
- **Environment-Based Auth Headers:** Reads `RECORDER_API_ENCRYPTED_KEY`, `RECORDER_API_PASSWORD`, and `RECORDER_API_TOKEN` from environment variables rather than hardcoding tokens.
- **CSV Export:** Writes extracted records into `document_data.csv`.

## Project Structure

```text
sacramento-recorder-index-scraper/
├── recordersdo.py       # Paginated county recorder API scraper
├── .env.example         # API authentication header template
├── requirements.txt
├── .gitignore
└── README.md
```

## Tech Stack

- **Python 3**
- **HTTP & HTML Cleanup:** `requests`, `beautifulsoup4`
- **Configuration:** `python-dotenv`

## Setup & Usage

1. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate

   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and populate the required API header values:

   ```bash
   cp .env.example .env
   ```

3. Adjust `BASE_PARAMS` (such as `FilingCode`, `MinRecordedDate`, `MaxRecordedDate`, and `SearchText`) in `recordersdo.py` as needed, then run:

   ```bash
   python recordersdo.py
   ```

## Disclaimer

This project is intended for educational and portfolio demonstration purposes only. Comply with Sacramento County's terms of access and rate limits when querying public record APIs.
