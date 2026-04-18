# Limitations

## OCR quality is a major bottleneck

Tesseract works well on clean printed documents but can fail on:

- low-resolution scans
- handwriting
- unusual fonts
- skew
- dense layouts
- tables
- visually complex forms

A stronger OCR/layout model would improve the evidence layer.

## The router is intentionally narrow

The base router handles a small set of transparent operations.

It does not solve arbitrary visual reasoning, charts, diagrams, handwriting or multi-page reasoning.

## Key-value parsing is not general document understanding

The field extractor is strongest on documents with explicit labels.

Complex tables and free-form layouts require more sophisticated layout analysis.

## Synthetic invoices are a controlled test

They verify end-to-end software behavior and tool routing.

They are not a substitute for performance on DocVQA or production documents.

## Arithmetic questions assume identifiable fields

The calculator is reliable only after the correct numeric fields have been selected.

A field-selection error can still produce a mathematically correct calculation over the wrong numbers.

## ANLS does not measure evidence faithfulness

A text answer can score well even if it came from the wrong evidence.

DocPilot therefore logs evidence line IDs and tool traces in addition to answer metrics.

## Single-page focus

The base app and benchmark operate on one image per document. The internal document representation supports multiple pages, but cross-page reasoning is not developed into a full benchmark here.
