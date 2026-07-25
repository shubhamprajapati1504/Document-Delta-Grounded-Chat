# Document Delta & Grounded Chat

Compare two technical-document revisions, identify meaningful changes, and ask cited questions about the base revision, revised revision, or their delta.

This is a deliberately narrow Applied AI prototype: it prioritizes a reliable, inspectable PDF pipeline over a broad but opaque product. The core delta is deterministic; an LLM is optional and is never required for a useful answer.

## What it does

- Ingests native PDFs and scanned PDFs (OCR) behind one format-adapter interface.
- Normalizes content into a format-agnostic canonical representation: document metadata, pages, text items, kinds, and bounding boxes.
- Aligns revisions deterministically and emits typed `added`, `removed`, `modified`, and `moved` events with locations and confidence.
- Produces machine-readable JSON, a readable Markdown delta report, and a revised-PDF markup overlay.
- Provides grounded chat over both revisions and the delta report, with PID or delta citations on every answer.
- Writes request traces, JSONL logs, delta/retrieval metrics, and a runnable evaluation scorecard.

## Quick start

Requirements: Python 3.10+ and, for scanned PDFs, a local [Tesseract](https://github.com/tesseract-ocr/tesseract) installation available on `PATH`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .
```

Generate the synthetic samples and compare the native pair:

```powershell
python scripts/generate_samples.py
python -m src.cli compare --base data/samples/native/rev-a.pdf --revised data/samples/native/rev-b.pdf --out artifacts/demo
```

Open these outputs afterwards:

- `artifacts/demo/delta.json` — structured delta contract
- `artifacts/demo/delta_report.md` — human-readable report
- `artifacts/demo/revised_markup.pdf` — delta overlay
- `artifacts/demo/traces/<request-id>.json` — timings and telemetry

On systems with `make`, the equivalent is `make demo`. On Windows, the explicit Python commands above are the most portable option.

## Chat

### Browser UI

```powershell
python -m streamlit run app.py
```

Upload a base and revised PDF, select **Compare revisions**, then ask a question. The default **Deterministic grounded mode** makes no network request and no paid API call. It formats only retrieved source evidence into cited answers.

If `GEMINI_API_KEY` is present, **Use Gemini for answer wording** becomes an explicit opt-in in the sidebar. Gemini receives only retrieved evidence and must return cited JSON. Invalid, incomplete, or token-limited output falls back safely to the deterministic answer path.

### Terminal chat

```powershell
python -m src.cli chat --base data/samples/native/rev-a.pdf --revised data/samples/native/rev-b.pdf --out artifacts/chat-demo
```

Optional Gemini mode:

```powershell
$env:GEMINI_API_KEY = 'your-key'
python -m src.cli chat --base data/samples/native/rev-a.pdf --revised data/samples/native/rev-b.pdf --out artifacts/gemini-demo --llm
```

## Deploy to Streamlit Community Cloud

The browser UI can be hosted directly from a GitHub repository. `requirements.txt` declares Python packages and `packages.txt` installs Tesseract for the scanned-PDF OCR path.

1. Push this repository to GitHub. Never commit `.env`, `.streamlit/secrets.toml`, or API keys.
2. Go to [share.streamlit.io](https://share.streamlit.io), sign in, and select **Create app**.
3. Choose the repository and branch, set the entrypoint file to `app.py`, then select **Deploy**.
4. Leave secrets empty for the free deterministic grounded chat mode. If you want optional Gemini wording, add `GEMINI_API_KEY = "..."` in the platform's secrets settings—never in the repository.
5. Share the resulting `streamlit.app` URL. Future pushes to the chosen branch redeploy the app.

For a public demo, use only synthetic/non-sensitive documents. Uploaded files are processed in the running app session; this prototype does not provide authentication, durable storage, or enterprise data controls.

Useful questions for the richer sample include:

- `What changed in the design conditions?`
- `What changed to the pump casing design pressure and flange class?`
- `What new PLC logic was added?`
- `What must now be verified during site commissioning?`
- `What is the revised discharge-line diameter?`

## Architecture

```mermaid
flowchart LR
  A["PID A / base"] --> I["Format adapters"]
  B["PID B / revised"] --> I
  I --> C["Canonical document\ntext, kind, page, bounding box"]
  C --> D["Deterministic alignment\nand delta engine"]
  D --> R["JSON + Markdown report\n+ markup overlay"]
  C --> X["Retrieval index"]
  R --> X
  X --> G["Grounded answer\nwith citations"]
  G --> O["Trace + JSONL logs"]
```

### Format adapters

`src/ingest/base.py` defines the ingestion seam. `NativePdfAdapter` extracts born-digital PDF text and coordinates; `ScannedPdfAdapter` performs OCR; `DwgAdapter` is registered behind the same interface and fails explicitly until a DWG-to-DXF conversion/parser is configured. This demonstrates two formats end-to-end without pretending that DWG support is complete.

### Delta logic

`src/delta/engine.py` aligns normalized text in two passes: exact match first, then best same-page fuzzy match constrained by item kind. Modified matches become a single typed delta rather than an artificial remove/add pair; unchanged text at a different location becomes `moved`. Each result retains the old and new text, page, bounding box, stable ID, confidence, and confidence reason.

This is intentionally deterministic. An LLM should not be trusted to manufacture the structural source of truth for a revision diff.

### Grounded chat

`src/chat/index.py` retrieves candidates from PID A, PID B, and delta entries. `src/chat/answer.py` answers from that evidence only. Citations take the form `[PID:base p2]`, `[PID:revised p1]`, or `[DELTA:delta-003]`. When the evidence does not support a response, the system says so rather than inventing one.

The no-API answer composer is a dependable baseline. The optional Gemini client is provider-isolated in `src/chat/llm.py`; it is constrained to retrieved evidence and rejected if it returns incomplete JSON or reaches its output-token limit.

## Observability

Each CLI compare/chat run writes:

- a correlation/request ID;
- stage timings for ingestion, delta, report/markup, and retrieval/answering;
- delta counts and retrieval-hit statistics;
- optional LLM model, token, and cost telemetry;
- captured errors, including parsing/OCR/provider failures;
- a trace JSON file and append-only JSONL event record.

Inspect `artifacts/<run>/traces/` and `artifacts/<run>/logs/events.jsonl`. The lightweight file-based design keeps the submission self-contained and makes each run auditable without an external observability service.

## Evaluation

```powershell
python scripts/generate_samples.py
python -m eval.run_eval
# or: make eval
```

The harness uses labeled synthetic deltas and Q&A pairs in `eval/datasets/labels.json`. It reports typed delta precision/recall/F1, cross-page move recall, chat correctness, and citation accuracy. It is deterministic and regression-friendly: compare its JSON scorecard before and after a change.

Run basic tests with:

```powershell
python -m unittest discover -s tests -v
```

## Sample data

All included samples are synthetic; see `data/samples/PROVENANCE.md`.

- `native/` — editable born-digital PDF revisions
- `scanned/` — rasterized PDF revisions for the OCR path
- `moved/` — unchanged content relocated between pages
- `rich/` — a more detailed process-water specification pair for demo questions

## Trade-offs and known limitations

- Alignment is line-level and optimized for readable notes/specifications. It is not yet geometry-aware enough for dense P&IDs, tables, or raster drawing callouts.
- Retrieval is lightweight lexical scoring, not semantic embeddings; asking with document terms produces the best results.
- OCR remains vulnerable to faint, rotated, handwritten, and low-resolution annotations.
- DWG is an honest seam, not a claimed implementation. A production version would use an ODA/DXF conversion path and compare layers, blocks, dimensions, and geometry.
- Markup highlights revised-side change regions; it does not yet render a full redline treatment for removed content.

## What I would do next

1. Add title-block/sheet matching, geometric anchors, and table-cell extraction.
2. Use hybrid lexical + embedding retrieval with retrieval-quality evaluation.
3. Add a review queue for low-confidence changes and human feedback labels.
4. Implement DWG/DXF entity parsing and document-set (multi-sheet) alignment.
5. Add load tests, cost/latency budgets, and a small metrics dashboard for multi-user deployments.

## Repository map

```text
src/
  canonical/       Format-neutral data model
  ingest/          Native PDF, scanned PDF, and DWG adapter seam
  delta/           Alignment, deterministic delta, and report renderer
  chat/            Retrieval, optional provider client, grounded answers
  markup/          Revised-PDF delta overlay
  observability/   Per-request traces and JSONL logs
eval/              Labels, metrics, and runnable scorecard
data/samples/      Synthetic document pairs and provenance
```