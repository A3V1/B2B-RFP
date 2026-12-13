# B2B RFP Automation

Review electrical and cable requests for proposals in a local web dashboard. Upload a PDF or DOCX, inspect the extracted text, and optionally use AI to compare requirements with the sample product catalog and draft a proposal.

**Try it locally without an API key.** Upload and text extraction run on your computer. AI analysis sends document content to OpenRouter and its model providers and may incur charges. Use a sample document first.

## Quick start

Use Git and Python 3.13. Run the commands from the repository root after cloning. The dashboard is served by FastAPI and needs no JavaScript build step.

```sh
git clone https://github.com/A3V1/B2B-RFP.git
cd B2B-RFP
```

### Windows PowerShell

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.seed_new_schema
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

### macOS or Linux

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m scripts.seed_new_schema
python -m uvicorn app.main:app --reload
```

Open [the dashboard](http://127.0.0.1:8000/) or [interactive API docs](http://127.0.0.1:8000/docs). Stop the server with Ctrl+C.

The seed command creates tables, imports products from `data/components_enhanced.csv`, and adds sample manufacturers and prices. Repeating it skips existing product SKUs. It does not update existing prices.

## First document

1. Save a Word document containing “Supply 100 metres of 1.1 kV copper cable” as a DOCX.
2. Choose **Upload RFP**, select the document, then click **Upload & Extract**. Check that the preview contains the sentence.
3. To continue, configure OpenRouter below. Click **Proceed to Analysis** and **Start Analysis**.
4. Review matches and recommendations under **Results**. Export JSON or open **Proposal** to print or save a PDF. Verify specifications and pricing before sharing a draft.

## Configuration

Defaults work without an environment file. To change them, copy `.env.example` to `.env` in the repository root if you do not already have one. Use `Copy-Item .env.example .env` in PowerShell or `cp .env.example .env` on macOS/Linux. Restart the server after editing. Shell environment variables override the file.

| Variable | Default | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | `sqlite:///./rfp.sqlite3` | Local database for documents and catalog data |
| `UPLOAD_DIR` | `./uploads` | Original uploaded files |
| `OPENROUTER_API_KEY` | Empty | Set a private API key for analysis |
| `OPENROUTER_MODEL` | `openrouter/fusion` | Set a model ID available to your OpenRouter account |

Keep credentials out of Git. For PostgreSQL, create an empty database and set `DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@localhost:5432/rfp` with your own connection details. Run the seed command against that database. Changing the URL does not migrate existing data. If you previously relied on a built-in PostgreSQL connection, set the URL explicitly to keep using that database.

## Development

Run `python -m pytest -q` in the activated environment, or `.\.venv\Scripts\python.exe -m pytest -q` in PowerShell. The smoke test uses a temporary database, seeds twice, loads the dashboard and uploads and extracts a generated DOCX. It makes no paid AI calls.

| Location | What to edit |
| --- | --- |
| `static/dashboard.html`, `static/css/dashboard.css`, `static/js/dashboard.js` | Layout, monochrome theme, interactions and print styles |
| `app/main.py`, `app/v1/routes.py` | FastAPI startup and endpoints |
| `app/services/extractor.py` | PDF and DOCX text extraction |
| `app/agents/` | LangGraph workflow, OpenRouter client and product matching |
| `app/db/`, `app/config.py` | SQLAlchemy models, sessions and configuration |
| `scripts/seed_new_schema.py` | Sample catalog import |

## Limitations and troubleshooting

- **Empty preview** — image-only PDFs need OCR first. Convert legacy Word DOC files to DOCX before uploading.
- **No matches** — check the seed summary and confirm the server and seed command use the same working directory and database.
- **Analysis fails** — check your key, model access, account balance and network connection. Restart after changing configuration.
- **Missing icons** — Font Awesome loads from a CDN. The dashboard uses text labels for navigation.
- **Local use** — the API has no user authentication. Keep the server on localhost and use trusted documents. Original files and extracted text persist locally. Recent document names are stored in browser storage. Clearing browser history does not delete files or database records.
