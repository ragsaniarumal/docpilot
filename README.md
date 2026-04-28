# DocPilot

**Question-directed tool use for document visual question answering**

DocPilot asks:

> **Instead of sending every document question through one opaque model, can a system decide what operation is needed, use only the relevant document tools, and return an auditable answer with evidence?**

The project is built around document images and supports a real **DocVQA** evaluation path, but its core tool-routing benchmark can run completely locally.

## Why this project?

A basic document chatbot often looks like:

```text
document
   ↓
OCR everything
   ↓
stuff text into model
   ↓
answer
```

DocPilot makes the intermediate reasoning explicit:

```text
document image
      ↓
OCR + layout lines
      ↓
question router
      ↓
┌──────────┬─────────┬────────────┬────────────┐
lookup     count     arithmetic    existence
  ↓          ↓           ↓             ↓
field       line       calculator    evidence
search      count      + sources       check
      \       |          |             /
       └──────┴──────────┴─────────────┘
                     ↓
              answer + evidence
              + complete tool trace
```

That gives an interviewer something concrete to inspect:

- why a tool was chosen;
- what OCR evidence was used;
- what calculation was performed;
- why the agent abstained.

## Real benchmark path: DocVQA

The official DocVQA dataset contains roughly **50K questions over 12K document images** and evaluates answers with **Average Normalized Levenshtein Similarity (ANLS)**.

DocPilot does not redistribute that dataset. Download it under the official challenge terms and create a local manifest before evaluation.

The repository does **not** contain fabricated DocVQA scores.

## Tools

### OCR

Tesseract converts each image into document lines with:

```text
line ID
page
text
bounding box
OCR confidence
```

### Field lookup

Key-value structures such as:

```text
Invoice Number: INV-2026012
Customer: Mira Joshi
Subtotal: $247.80
```

are parsed into labelled fields with source line IDs.

### Text retrieval

TF-IDF ranks OCR lines relevant to the question.

### Counter

Questions such as:

```text
How many items are listed?
```

route to a line-count operation instead of free-form generation.

### Calculator

Arithmetic questions identify document fields first and then call a restricted calculator.

Examples:

```text
subtotal + shipping
total - subtotal
shipping / total * 100
```

### Abstention

If the requested field cannot be supported confidently:

```text
<ABSTAIN>
```

is returned rather than inventing a value.

## Question router

The current transparent router distinguishes:

```text
lookup
count
addition
difference
percentage
existence
```

This deliberately keeps the experiment inspectable.

A future LLM/VLM router can be compared against exactly the same tool interface.

## Synthetic image benchmark

The repository includes a real end-to-end benchmark that generates invoice **images**, not hidden structured QA records.

Each image contains:

- invoice number
- date
- customer
- subtotal
- shipping
- tax
- total
- 2–4 line items

Questions test:

- direct lookup
- addition
- subtraction/difference
- percentage calculation
- item counting
- deliberate missing-field abstention

Pipeline:

```text
generated invoice PNG
       ↓
Tesseract OCR
       ↓
field parsing
       ↓
tool routing
       ↓
tool execution
       ↓
answer
```

Run it:

```bash
python scripts/make_synthetic_documents.py \
  --output-dir data/synthetic \
  --documents 20

python scripts/run_benchmark.py \
  --manifest data/synthetic/manifest.csv \
  --output-dir experiments/synthetic
```

Outputs:

```text
experiments/synthetic/
├── predictions.csv
└── summary.json
```

Metrics:

- tool-route accuracy
- exact match
- ANLS
- abstention rate

The committed synthetic summary is explicitly a **controlled software benchmark**, not a DocVQA result.

### Measured synthetic result

I ran the complete OCR-to-answer pipeline on **20 generated invoice images / 160 questions**:

```text
Tool-route accuracy   100.0%
Exact match            98.1%
ANLS                    0.998
Abstention rate        12.5%
```

The 12.5% abstention rate is expected: every document contains one deliberately unanswerable `discount code` question.

There were only three exact-match misses. In each case Tesseract read the surname:

```text
Iyer -> lyer
```

while the correct answer was otherwise recovered. Those answers still received 0.9 normalized similarity, which is why ANLS remained high.

This result is useful mainly because it exposes the pipeline's real bottleneck: **OCR errors can survive correct routing and evidence selection**. The exact run summary is stored in `experiments/synthetic_benchmark_summary.json`.

## Preparing a real dataset

After downloading DocVQA or another permitted document-QA dataset, create a CSV containing the question/image association.

Normalize it:

```bash
python scripts/prepare_manifest.py \
  --input local_questions.csv \
  --document-id-column document_id \
  --image-column image \
  --question-column question \
  --answer-column answers \
  --images-dir path/to/images \
  --output data/real_manifest.csv
```

The normalized format is simply:

```text
document_id
image_path
question
answers
```

Then:

```bash
python scripts/run_benchmark.py \
  --manifest data/real_manifest.csv \
  --output-dir experiments/real
```

## Interactive app

```bash
python -m pip install -e ".[app]"
streamlit run app/streamlit_app.py
```

Upload a document image and ask a question.

The app shows:

- answer
- selected intent
- confidence
- evidence line IDs
- OCR text
- complete tool trace

## Repository layout

```text
.
├── configs/
├── docs/
├── experiments/
├── scripts/
│   ├── make_synthetic_documents.py
│   ├── run_benchmark.py
│   └── prepare_manifest.py
├── src/docpilot/
│   ├── schema.py
│   ├── ocr.py
│   ├── fields.py
│   ├── retrieval.py
│   ├── router.py
│   ├── tools.py
│   ├── agent.py
│   ├── metrics.py
│   └── evaluation.py
├── app/
└── tests/
```

## Installation

Tesseract must be installed on the system.

Ubuntu:

```bash
sudo apt-get install tesseract-ocr
```

Then:

```bash
python -m pip install -e ".[dev]"
pytest -q
```

## What should the project demonstrate?

The useful analysis is not just:

> DocPilot got X% accuracy.

It should break failure down into:

```text
OCR failure
vs
wrong tool route
vs
wrong evidence field
vs
calculator/extraction failure
vs
correct abstention
```

That is why every answer retains its tool trace and evidence IDs.

## Limitations

- Tesseract struggles with visually complex documents.
- The router covers a deliberately narrow tool set.
- Key-value parsing is not full layout understanding.
- Synthetic invoices are a controlled test, not a substitute for DocVQA.
- ANLS measures answer similarity, not evidence correctness.
- Multi-page reasoning is not the focus of the current version.

See [`docs/limitations.md`](docs/limitations.md).

## Reference

Mathew et al.  
**DocVQA: A Dataset for VQA on Document Images**
