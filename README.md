# PageWise

**A local-first RAG app for chatting with your PDFs.** Upload one or more documents, build a local vector index, ask questions, and see exactly which pages the answer came from. Everything runs on your machine using open-source models, so no documents leave your computer.

![Pagewise demo](docs/assets/pagewise-demo.gif)

## Features

- Upload and index one or more PDFs together
- Ask questions answered by a local LLM through **Ollama** (Mistral, Llama 3.2, Phi-3)
- Retrieve passages from a persistent **Chroma** vector store
- Cited answers with source file, page number and snippet
- Jump from an answer to the matching page in a built-in PDF viewer
- Cached indexes so repeat runs are fast
- Clear error messages when Ollama is offline or a model is missing

## Tech Stack

| Layer | Tools |
|---|---|
| UI | Streamlit |
| LLM | Ollama (Mistral by default) |
| Orchestration | LangChain |
| Vector store | Chroma (persistent, local) |
| Embeddings | Sentence-Transformers (`thenlper/gte-small`) |
| PDF parsing | PyPDF |
| Packaging | Docker, `pyproject.toml` |

## How It Works

```mermaid
flowchart LR
    A[User] --> B[Streamlit UI]
    B --> C[PDF Upload]
    C --> D[Load PDFs<br/>pdf_utils.py]
    D --> E[Section-aware chunking<br/>rag.py]
    E --> F[Embeddings]
    F --> G[(Chroma index<br/>.chroma/)]
    B --> H[Question]
    H --> I[Retrieve + Rerank]
    G --> I
    I --> J[Evidence check]
    J --> K[Ollama LLM]
    K --> L[Answer + citations]
    L --> B
```

1. **Load:** PDFs are read page by page into documents with source metadata.
2. **Chunk:** Text is split by detected section headings, then into overlapping chunks (default 900 characters, 180 overlap).
3. **Index:** Chunks are embedded and stored in a persistent Chroma collection.
4. **Retrieve:** The question pulls the top candidates (default 8) by vector similarity.
5. **Rerank:** Candidates are rescored by combining the vector score (70%), keyword overlap with the question (22%), and a small section bonus. The top 4 are kept.
6. **Check evidence:** The app scores how strong the retrieved evidence is and tells the model (and the user) when support is weak.
7. **Answer:** The selected context and chat history go to the local LLM, and the answer is shown with evidence cards and page links.

## Getting Started

### Prerequisites

- Python 3.9 or newer
- [Ollama](https://ollama.com) installed

### 1. Clone and install

```bash
git clone https://github.com/<your-username>/PageWise-RAG.git
cd PageWise-RAG
python -m venv .venv

# macOS / Linux
source .venv/bin/activate
# Windows (PowerShell)
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 2. Pull a local model

```bash
ollama pull mistral
ollama serve        # skip if Ollama is already running
```

### 3. Download the embedding model (one time)

The app loads embeddings from local files only, so download the model once while you are online:

```bash
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('thenlper/gte-small')"
```

### 4. Run

```bash
streamlit run app.py
```

Open http://localhost:8501, upload PDFs, click **Process**, then start asking questions. Press `Enter` to send and `Shift+Enter` for a new line.

## Configuration

These can be changed in the app sidebar:

| Setting | Default | Notes |
|---|---|---|
| LLM model | `mistral` | Options: `mistral`, `llama3.2`, `phi3` (must be pulled in Ollama) |
| Embedding model | `thenlper/gte-small` | Or `sentence-transformers/all-MiniLM-L6-v2` |
| Chunk size | 900 | Changing it rebuilds the index |
| Chunk overlap | 180 | Changing it rebuilds the index |
| Retrieval candidates | 8 | Applied at answer time |
| Final sources | 4 | Applied at answer time |

Set `OLLAMA_HOST` if Ollama runs somewhere other than `http://127.0.0.1:11434`.

## Caching

- Indexes are stored in `.chroma/`.
- The cache key combines the document content with the embedding model, chunk size and chunk overlap, so the same PDFs with the same settings reuse the index.
- Cache metadata (filenames, chunk and page counts, created and last-accessed time) is saved alongside each index.
- Caches unused for 14 days are removed automatically.
- Use **Clear current cache** or **Clear all caches** in the app, or delete the `.chroma/` folder.

## Testing

The project has 48 unit and mocked integration tests covering retrieval, reranking, caching, PDF loading, source formatting, embedding errors and UI failure handling.

```bash
python -m unittest discover -s tests -v
```

Syntax check:

```bash
python -m py_compile app.py rag.py pdf_utils.py source_utils.py ui.py htmlTemplates.py
```

## Docker

```bash
docker build -t pagewise .
docker run --rm -p 8501:8501 -e OLLAMA_HOST=http://host.docker.internal:11434 pagewise
```

The container runs only the app. Ollama must be running on the host (or elsewhere) and reachable through `OLLAMA_HOST`.

## Project Structure

```
PageWise-RAG/
├── app.py              # Streamlit entry point and page layout
├── ui.py               # Chat, controls, evidence panel, status messages
├── rag.py              # Chunking, retrieval, reranking, caching, LLM chain
├── pdf_utils.py        # PDF loading, hashing, viewer embedding
├── source_utils.py     # Source formatting and highlighting
├── htmlTemplates.py    # CSS and HTML snippets
├── tests/              # Unit and mocked integration tests
├── Dockerfile
├── pyproject.toml
└── requirements.txt
```

## Limitations

- **Text PDFs only.** Text is extracted with PyPDF, so scanned or image-only PDFs need OCR first.
- **Heuristic reranking.** The reranker uses keyword overlap, not a trained cross-encoder, so it can miss paraphrased matches.
- **Heuristic guardrail.** The evidence thresholds are hand-tuned and have not been benchmarked on a labelled dataset.
- **Answer quality depends on the local model.** Small models such as Phi-3 can be less accurate on complex questions.
- **Needs local resources.** Ollama and the embedding model must be installed on the machine, so Streamlit Community Cloud is not a good fit unless the LLM is replaced with a hosted endpoint.
- **No formal evaluation yet.** There are no retrieval or answer-quality metrics such as recall@k.

## Roadmap

- OCR support for scanned PDFs
- Cross-encoder reranking
- Retrieval evaluation on a labelled question set
- Swappable vector store (for example Qdrant)

## Troubleshooting

**Chat is disabled or Ollama is offline:** run `ollama serve`, then check `ollama list`. Pull the selected model with `ollama pull <model>`.

**Embedding model could not be loaded:** run the one-time download in step 3 of Getting Started, or point the setting at a local model folder.

**PDF processing fails:** try another PDF to rule out corruption, clear the current cache, and process again.

**Cache clear fails on Windows:** close any running chat or indexing action and try again. The app retries short file locks automatically.

## License

MIT License. See [LICENSE](LICENSE).

## Author

**Dennis Marc Zaman**: [LinkedIn](https://www.linkedin.com/) · [GitHub](https://github.com/)
