# Experiments

## Synthetic end-to-end benchmark

Generate document images:

```bash
python scripts/make_synthetic_documents.py \
  --output-dir data/synthetic \
  --documents 20
```

Run OCR + agent evaluation:

```bash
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

The committed `synthetic_benchmark_summary.json` is a controlled software benchmark and must not be reported as a DocVQA score.

## Real document manifest

After downloading a permitted document-QA dataset locally, create a CSV with the corresponding image paths, questions and answers.

Then normalize it:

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

Run the same agent:

```bash
python scripts/run_benchmark.py \
  --manifest data/real_manifest.csv \
  --output-dir experiments/real
```
