# Demo walkthrough

This is a 2–4 minute walkthrough script for the Document Delta & Grounded Chat submission. It demonstrates the core pipeline, grounding, observability, and evaluation without requiring a paid API.

## Before recording

```powershell
python scripts/generate_samples.py
python -m src.cli compare --base data/samples/rich/rev-a-process-water-spec.pdf --revised data/samples/rich/rev-b-process-water-spec.pdf --out artifacts/rich-demo
python -m streamlit run app.py
```

Keep these open:

- the Streamlit app;
- `artifacts/rich-demo/delta_report.md`;
- `artifacts/rich-demo/delta.json`;
- `artifacts/rich-demo/revised_markup.pdf`;
- a terminal for `python -m eval.run_eval`.

## Recording script

### 0:00–0:20 — Frame the problem

> “This prototype compares two technical-document revisions and produces a structured, reviewable delta. It supports native and scanned PDFs behind the same ingestion interface, then lets users ask grounded questions with citations.”

Show the sidebar and upload `data/samples/rich/rev-a-process-water-spec.pdf` as PID A and `rev-b-process-water-spec.pdf` as PID B. Leave **Scanned PDFs (OCR)** off for this pair, then select **Compare revisions**.

### 0:20–0:50 — Show the delta, not just a text diff

Point to the added/removed/modified/moved counts and open **View structured delta report**.

> “The delta is deterministic, not LLM-generated. Each entry has a stable ID, type, page and region, old/new text, confidence, and the reason for that confidence. Alignment is exact-text first, then same-page fuzzy matching.”

Open `artifacts/rich-demo/delta.json` and briefly show one entry such as `delta-003`: the discharge-header pressure change from 10/12 bar(g) to 12/16 bar(g).

### 0:50–1:15 — Show visual markup

Open `artifacts/rich-demo/revised_markup.pdf`.

> “The revised-side markup is a bonus artifact that puts the computed deltas back onto the source page. It gives a reviewer a fast path from a change record to the document region.”

### 1:15–2:00 — Grounded chat without a paid API

In the app, leave **Use Gemini for answer wording** off. Ask:

```text
What changed in the design conditions?
```

Call out the cited bullets: discharge pressure, maximum design pressure, discharge-line diameter, and pump casing/flange requirement. Point to citations such as `[DELTA:delta-003]`.

Then ask one focused follow-up:

```text
What new PLC logic was added?
```

> “The default chat path is deterministic and free: it only formats retrieved evidence, so it cannot create an uncited claim. Gemini is optional and isolated behind a provider interface; incomplete model output is rejected and safely falls back to this mode.”

### 2:00–2:30 — Observability

Open the newest file in `artifacts/rich-demo/traces/` and then `artifacts/rich-demo/logs/events.jsonl`.

> “Every request has a correlation ID, stage timings, delta counts, retrieval statistics, and captured failures. If Gemini is enabled, the same trace records model, token, and cost telemetry. This is intentionally file-based so the submission remains inspectable without external infrastructure.”

### 2:30–3:00 — Evaluation and honest limits

Run:

```powershell
python -m eval.run_eval
```

> “The eval harness reports delta precision, recall, F1, move recall, chat correctness, and citation accuracy from labeled synthetic pairs. The key known limitation is OCR quality on faint, rotated, handwritten, or low-resolution annotations. I deliberately chose reliable PDF plus scanned-PDF support over claiming incomplete DWG parsing.”

### Closing — 10 seconds

> “With more time, I would add geometry-aware anchors and table parsing, hybrid retrieval with retrieval-quality evaluation, a review workflow for low-confidence changes, and true DWG/DXF entity comparison.”

## Optional OCR add-on

If Tesseract is installed, repeat the first comparison with:

```text
data/samples/scanned/rev-a-scan.pdf
data/samples/scanned/rev-b-scan.pdf
```

Enable **Scanned PDFs (OCR)** before comparing. Keep this as an optional clip: it proves the adapter seam without distracting from the main rich-document demo.
