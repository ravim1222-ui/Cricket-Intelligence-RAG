# Cricket Intelligence RAG — local MVP

## What is included
FastAPI backend, Streamlit dashboard, PostgreSQL + pgvector schema, Cricsheet JSON ingestion, document chunking/embedding, RAG retrieval, player comparison, match analysis and team summaries.

## Run locally
1. Install Docker Desktop and Python 3.11+.
2. Copy `.env.example` to `.env`.
3. Start database: `docker compose up -d db`
4. Create venv and install: `pip install -r requirements.txt`
5. Download permitted Cricsheet JSON files from https://cricsheet.org/downloads/ and extract them under `data/raw/`.
6. Import: `python -m ingestion.ingest_cricsheet --path data/raw`
7. Start API: `uvicorn api.main:app --reload`
8. In another terminal: `streamlit run frontend/app.py`
9. API docs: http://localhost:8000/docs ; UI: http://localhost:8501

## Add RAG documents
Use the dashboard's Add knowledge section or POST `/documents` with `title`, `text`, and `source`. Set `OPENAI_API_KEY` in `.env` to enable OpenAI embeddings and GPT answer generation. Without a key, PostgreSQL full-text retrieval and evidence excerpts are used.

## Data
Cricsheet is a historical ball-by-ball source; coverage depends on the competition/format archives you import. Check source terms and attribution. The importer targets Cricsheet JSON; inspect and test files from each archive before large imports. This MVP does not include a live-score provider.

## Important metric caveats
Player comparison currently calculates runs, balls faced, fours, sixes and a rough wicket count from imported deliveries. It does not yet calculate official batting average (dismissal-based), economy, bowling average, phase splits, or full fielding statistics. Bowling conceded runs in the match view is a simple total and should be refined for byes/leg-byes and penalty cases before publishing. Confirm statistics against trusted scorecards.

## Production next steps
Add robust player identity mapping, deduplication/versioning, ingestion job tracking, official dismissal-based averages, bowling economy, tests, auth, caching, monitoring, backups, live data provider, source citations and cloud secrets management. Obtain rights for any third-party commentary/reports before indexing or redistributing.
