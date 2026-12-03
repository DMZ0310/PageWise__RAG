# Pagewise

Pagewise is a local-first Streamlit app for chatting with PDF documents. It is designed as a practical LLM engineering and retrieval-augmented generation project: upload one or more PDFs, build a local retrieval index, ask grounded questions in a chat UI, and inspect the cited evidence and document pages side by side.

## Why This Project Matters

This project demonstrates applied skills in:

- LLM application engineering
- retrieval-augmented generation (RAG)
- LangChain-based orchestration
- local model integration with Ollama
- prompt and retrieval pipeline design
- evidence-grounded answer UX
- caching, testing, and production-style hardening

Rather than being a toy chat wrapper, Pagewise focuses on the parts that matter in real AI product work: document ingestion, chunking, reranking, answer grounding, source inspection, cache reuse, failure handling, and a usable end-to-end interface.

## What It Does

- Upload and index one or more PDFs together
- Ask questions with an Ollama-backed local LLM
- Retrieve grounded passages from a local Chroma vector store
- Show cited evidence with source file, page number, and snippet
- Jump from answers to the matching PDF page
- Reuse cached indexes for faster repeat runs

## AI / LLM Engineering Highlights

- Built a local RAG pipeline over PDFs using LangChain, Chroma, sentence-transformer embeddings, and Ollama.
- Added chunking, overlap, reranking, and evidence scoring to improve answer quality beyond naive similarity search.
- Designed the app to surface grounded answers with citations, source snippets, page numbers, and source-jump navigation.
- Implemented local cache persistence keyed by document content and index settings for faster repeat runs.
- Added model availability checks, offline-friendly behavior, and clearer failure handling for local LLM workflows.
- Covered key paths with unit and mocked integration tests for retrieval, caching, PDF loading, and UI flow.

## Stack

- Streamlit for the app UI
- Ollama for the local chat model
- LangChain for retrieval flow orchestration
- Chroma for persistent local vector storage
- Sentence Transformers / Hugging Face embeddings
- PyPDF for PDF loading

## Quick Start

### 1. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

Or install from the package metadata:

```powershell
pip install .
```

### 3. Make sure Ollama is running

Install the default local model:

```powershell
ollama pull mistral
```

Start Ollama in another terminal:

```powershell
ollama serve
```

### 4. Run the app

```powershell
streamlit run app.py
```

Then open [http://127.0.0.1:8501](http://127.0.0.1:8501).

## Preview

### Screenshots

#### Ingest

![Pagewise ingest flow](docs/assets/pagewise-ingest.png)

Upload one or more PDFs and build a reusable local index.

#### Chat

![Pagewise chat](docs/assets/pagewise-chat.png)

Chat with your PDFs in a clean, local-first interface.

#### Evidence

![Pagewise evidence panel](docs/assets/pagewise-evidence.png)

Inspect grounded evidence with source file, section, page, and confidence context.

#### Document Viewer

![Pagewise document viewer](docs/assets/pagewise-document.png)

Open the cited document page and review the original source side by side.

### Demo

![Pagewise demo](docs/assets/pagewise-demo.gif)

Short flow: upload, process, ask, inspect evidence, and jump to source.

## Architecture

```mermaid
flowchart LR
    A["User"] --> B["Streamlit UI<br/>app.py + ui.py"]
    B --> C["PDF Uploads"]
    C --> D["PDF Loading<br/>pdf_utils.py"]
    D --> E["Chunking + Metadata<br/>rag.py"]
    E --> F["Embeddings"]
    F --> G["Chroma Cache<br/>.chroma/"]
    B --> H["Question"]
    H --> I["Retrieve + Rerank<br/>rag.py"]
    G --> I
    I --> J["Ollama LLM"]
    J --> K["Answer + Evidence Summary"]
    K --> B
    B --> L["Evidence Panel + Document Viewer"]
```

## Retrieval Pipeline

1. PDFs are uploaded and loaded into structured document objects.
2. Documents are chunked with overlap and annotated with source metadata.
3. Chunks are embedded and stored in a persistent local Chroma index.
4. A user query retrieves candidate chunks from the vector store.
5. Retrieved chunks are reranked before final context selection.
6. The selected context is passed to a local Ollama model.
7. The app returns an answer together with evidence cards and source navigation.

## How To Use

1. Upload one or more PDF files.
2. Click `Process`.
3. Wait for indexing to finish.
4. Ask a question in the chat box.
5. Inspect the evidence panel and jump to source pages in the document view.

### Chat Shortcuts

- `Enter` sends the message
- `Shift+Enter` inserts a new line

## Local Model Notes

- The app expects Ollama to be available locally.
- The selected Ollama model must already be installed.
- The app now checks local model availability and disables chat if Ollama is offline or the chosen model is missing.

## Cache Behavior

- Chroma indexes are stored locally in `.chroma/`.
- Re-uploading the same PDFs with the same index settings usually reuses the cache.
- Cache keys include document content and index-affecting settings like:
  - embedding model
  - chunk size
  - chunk overlap
- The app stores lightweight cache metadata such as:
  - source filenames
  - chunk counts
  - page counts
  - created time
  - last accessed time
- Stale caches are cleaned up automatically after 14 days.

### Clearing Cache

Inside the app:

- `Clear current cache` removes the active document set only
- `Clear all caches` removes every cached index

From PowerShell:

```powershell
Remove-Item -Recurse -Force .chroma
```

## Configuration

The app supports configurable:

- Ollama model
- embedding model
- chunk size
- chunk overlap
- retrieval candidate count
- final source count

Changing indexing-related settings creates a different cache entry. Answer-time settings can change without rebuilding the index.

## Project Structure

- `app.py` - main Streamlit entrypoint and page layout
- `ui.py` - chat rendering, controls, evidence UI, and status rendering
- `rag.py` - retrieval, reranking, cache helpers, and conversation chain creation
- `pdf_utils.py` - PDF loading, hashing, and viewer embedding
- `source_utils.py` - source formatting and highlighting helpers
- `htmlTemplates.py` - custom CSS and chat/evidence HTML snippets
- `tests/` - unit and mocked integration tests

## Development

### Run tests

```powershell
python -m unittest tests.test_source_utils tests.test_pdf_utils tests.test_rag tests.test_rag_ranking tests.test_cache_management tests.test_ui_failures tests.test_app_integration
```

### Run a syntax check

```powershell
python -m py_compile app.py rag.py pdf_utils.py source_utils.py ui.py htmlTemplates.py
```

### Install in editable mode

```powershell
pip install -e .
```

## Packaging And Deployment

### Python package install

```powershell
pip install .
```

### Docker

Build:

```powershell
docker build -t pagewise .
```

Run:

```powershell
docker run --rm -p 8501:8501 pagewise
```

If Ollama is running outside the container:

```powershell
docker run --rm -p 8501:8501 -e OLLAMA_HOST=http://host.docker.internal:11434 pagewise
```

## Troubleshooting

### Ollama is offline or chat is disabled

- Make sure `ollama serve` is running
- Make sure your selected model is installed:

```powershell
ollama list
ollama pull mistral
```

### PDF processing fails

- Try a different PDF to rule out corruption
- Clear the current cache and process again
- Check that your embedding model is available locally if you are working offline

### Cache clear fails on Windows

- Close any in-progress chat/indexing action
- Wait a moment and try again
- The app now retries short-lived file locks automatically

### Dependency problems

```powershell
pip install --upgrade -r requirements.txt
```

If needed, recreate the virtual environment and reinstall.

## Notes

- `.env.example` is included for optional environment variables.
- This app is best suited for local use or private deployments where Ollama is reachable.
- Streamlit Community Cloud is not a great fit unless you replace the local Ollama dependency with a hosted model endpoint.
