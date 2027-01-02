# AdOpt-RAG
Modular conversational product recommendation application using FastAPI, Streamlit, ChromaDB, Sentence Transformers and Qwen.

## Architecture
- `frontend/streamlit_app.py`: chat UI and product cards
- `app/main.py`, `app/api/`: FastAPI application and endpoints
- `app/services/`: retrieval, Qwen generation, conversation orchestration
- `app/core/`: environment-based configuration
- `scripts/`: catalogue preparation and persistent vector indexing

## Setup (Python 3.11 recommended)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
If `py -3.11` is unavailable, create the environment using an installed supported Python version.

For NVIDIA GPU, install a CUDA-compatible PyTorch build from https://pytorch.org/get-started/locally/ before installing `requirements-cuda.txt`. Do not install BitsAndBytes on Intel Iris Xe / CPU-only machines.

## Prepare data
Place Amazon Electronics metadata Parquet files under `data/raw/amazon_electronics/`, then:
```bash
python scripts/prepare_catalogue.py --input-dir data/raw/amazon_electronics --output data/processed/electronics_catalogue.parquet --max-products 50000
```
Use `--max-products 0` for all rows (large RAM/disk requirements).

## Build Chroma index
```bash
python scripts/build_index.py
```
Indexing uses upsert and does not delete the existing collection.

## Configure and run
Copy `.env.example` to `.env`.
- CPU: `DEVICE=cpu`, `LOAD_IN_4BIT=false`. Qwen 3B CPU inference can be slow and memory-intensive.
- NVIDIA GPU: `DEVICE=auto`, `LOAD_IN_4BIT=true` (4-bit is attempted only if CUDA and BitsAndBytes are available).
- `ENABLE_LLM=false` enables retrieval with a transparent catalogue-based fallback answer.

Terminal 1:
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
Terminal 2:
```bash
streamlit run frontend/streamlit_app.py
```
Open `http://localhost:8501`; API docs are at `http://127.0.0.1:8000/docs`.

## API
`POST /api/v1/recommend` accepts `session_id`, `query`, and `top_k`.
`POST /api/v1/sessions/{session_id}/reset` resets a conversation.
`GET /api/v1/health` checks the index.

## Limitations
The Amazon metadata snapshot is not live inventory. Ratings and details may be stale; images are external. Session history is in-memory and is lost on API restart. Before public production, add authentication, rate limiting, persistent shared session storage, monitoring, HTTPS, secret management, and evaluation.
