#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont


CUSTOMERS = [
    "Aarav Mehta",
    "Nisha Rao",
    "Kabir Shah",
    "Mira Joshi",
    "Ananya Sen",
    "Rohan Iyer",
]


def font(size=32, bold=False):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
    ]
    for name in names:
        try:
            return ImageFont.truetype(name, size=size)
        except Exception:
            pass
    return ImageFont.load_default()


def draw_document(path, fields, items):
    image = Image.new("RGB", (1500, 1900), "white")
    draw = ImageDraw.Draw(image)
    title_font = font(46, bold=True)
    body_font = font(34)
    item_font = font(30)

    y = 80
    draw.text((90, y), "INVOICE", font=title_font, fill="black")
    y += 90

    for label, value in fields:
        draw.text(
            (100, y),
            f"{label}: {value}",
            font=body_font,
            fill="black",
        )
        y += 68

    y += 25
    draw.text((100, y), "LINE ITEMS", font=title_font, fill="black")
    y += 75

    for i, (name, price) in enumerate(items, start=1):
        draw.text(
            (115, y),
            f"Item {i}: {name} - ${price:.2f}",
            font=item_font,
            fill="black",
        )
        y += 60

    image.save(path)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output-dir", required=True)
    p.add_argument("--documents", type=int, default=20)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()

    rng = random.Random(args.seed)
    out = Path(args.output_dir)
    images = out / "images"
    images.mkdir(parents=True, exist_ok=True)

    qa_rows = []

    for i in range(args.documents):
        doc_id = f"invoice_{i:03d}"
        invoice_number = f"INV-{2026000 + i}"
        customer = CUSTOMERS[i % len(CUSTOMERS)]
        day = 10 + (i % 18)
        date = f"2026-03-{day:02d}"

        item_count = 2 + (i % 3)
        item_prices = [round(rng.uniform(35, 180), 2) for _ in range(item_count)]
        items = [
            (f"Product-{chr(65 + j)}", price)
            for j, price in enumerate(item_prices)
        ]
        subtotal = round(sum(item_prices), 2)
        shipping = float(8 + (i % 5) * 2)
        tax = round(subtotal * 0.08, 2)
        total = round(subtotal + shipping + tax, 2)

        fields = [
            ("Invoice Number", invoice_number),
            ("Date", date),
            ("Customer", customer),
            ("Subtotal", f"${subtotal:.2f}"),
            ("Shipping", f"${shipping:.2f}"),
            ("Tax", f"${tax:.2f}"),
            ("Total", f"${total:.2f}"),
        ]

        image_path = images / f"{doc_id}.png"
        draw_document(image_path, fields, items)

        questions = [
            (
                "What is the invoice number?",
                invoice_number,
                "lookup",
            ),
            (
                "What is the customer name?",
                customer,
                "lookup",
            ),
            (
                "What is the subtotal?",
                f"${subtotal:.2f}",
                "lookup",
            ),
            (
                "What is the subtotal plus shipping?",
                f"{subtotal + shipping:.2f}".rstrip("0").rstrip("."),
                "addition",
            ),
            (
                "How much larger is the total than the subtotal?",
                f"{total - subtotal:.2f}".rstrip("0").rstrip("."),
                "difference",
            ),
            (
                "How many items are listed?",
                str(item_count),
                "count",
            ),
            (
                "What percentage of the total is shipping?",
                f"{(shipping / total * 100):.2f}".rstrip("0").rstrip(".") + "%",
                "percentage",
            ),
            (
                "What is the discount code?",
                "<ABSTAIN>",
                "lookup",
            ),
        ]

        for question, answer, intent in questions:
            qa_rows.append(
                {
                    "document_id": doc_id,
                    "image_path": str(image_path),
                    "question": question,
                    "answers": json.dumps([answer]),
                    "expected_intent": intent,
                }
            )

    manifest = pd.DataFrame(qa_rows)
    manifest.to_csv(out / "manifest.csv", index=False)

    print(f"documents={args.documents}")
    print(f"questions={len(manifest)}")
    print(out / "manifest.csv")


if __name__ == "__main__":
    main()
