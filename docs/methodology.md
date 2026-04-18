# Methodology

## Research question

Can a document-question-answering system decide which operation is needed and produce an auditable answer from document evidence?

DocPilot focuses on **tool routing and evidence use**, not on training a large multimodal model.

## Pipeline

```text
document image
     ↓
OCR
     ↓
line + key/value representation
     ↓
question router
     ↓
┌─────────┬─────────┬─────────┬──────────┐
lookup    count     arithmetic  existence
  ↓         ↓           ↓          ↓
field      line       calculator   field
search     count      + evidence    check
     \       |           |          /
      └──────┴───────────┴─────────┘
                  ↓
             answer + trace
```

## OCR

The base implementation uses Tesseract through `pytesseract`.

OCR words are grouped by page/block/paragraph/line into evidence lines with:

- text
- page
- line ID
- bounding box
- mean OCR confidence

The agent never answers directly from an image array.

It reasons over the extracted evidence representation.

## Field extraction

Many business documents contain key-value lines:

```text
Invoice Number: INV-2026001
Customer: Mira Joshi
Subtotal: $173.40
```

DocPilot detects common label/value layouts and stores both the parsed value and source line ID.

The question is then compared to candidate labels using:

- token overlap
- phrase containment
- string similarity

## Question routing

The router assigns one of:

- `lookup`
- `count`
- `addition`
- `difference`
- `percentage`
- `existence`

The base router is deterministic so the tool-selection behavior is easy to inspect.

The project evaluates whether the router selected the intended operation separately from whether OCR and answer extraction were correct.

## Arithmetic

Arithmetic answers are not delegated to free-form generation.

The agent:

1. identifies numeric fields mentioned in the question;
2. parses their values;
3. constructs a restricted arithmetic expression;
4. executes it with a safe calculator;
5. returns the source line IDs as evidence.

Examples:

```text
subtotal + shipping
total - subtotal
shipping / total * 100
```

## Abstention

If a lookup field is not matched with enough confidence, the agent returns:

```text
<ABSTAIN>
```

rather than fabricating a value.

This is especially important for document QA because OCR may fail or the requested information may simply not exist.

## Synthetic document benchmark

The repository can generate clean invoice images with known ground truth.

Each document contains:

- invoice number
- date
- customer
- subtotal
- shipping
- tax
- total
- 2–4 line items

Questions cover:

- direct lookup
- addition
- difference
- percentage
- counting
- missing-field abstention

The image is rendered first and then passed through the same Tesseract OCR path as any external document.

Therefore the benchmark tests:

```text
image rendering
→ OCR
→ parsing
→ routing
→ tool execution
→ answer
```

rather than bypassing OCR with hidden structured values.

## Metrics

### Tool-route accuracy

Whether the router selected the expected operation.

### Exact match

Useful for synthetic ground truth.

### ANLS

DocVQA uses Average Normalized Levenshtein Similarity. The repository implements the standard single-answer normalization with a 0.5 similarity threshold and uses the best score over multiple accepted answers.

### Abstention rate

The fraction of questions for which DocPilot declined to answer.

For the synthetic suite, one deliberately missing field per document makes abstention behavior measurable.

## Real DocVQA path

DocVQA data must be obtained under the official challenge terms.

DocPilot does not redistribute the images.

`prepare_manifest.py` converts a locally prepared question/image table into:

```text
document_id
image_path
question
answers
```

Then the same benchmark runner can evaluate it.

No DocVQA benchmark number is claimed unless that real dataset has actually been run.
