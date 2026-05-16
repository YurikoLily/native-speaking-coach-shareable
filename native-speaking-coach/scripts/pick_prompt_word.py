#!/usr/bin/env python3
"""Pick a speaking prompt word from the bundled bank and avoid recent repeats."""

from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--bank",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "assets" / "word_bank.tsv",
        help="Path to the TSV word bank.",
    )
    parser.add_argument(
        "--history",
        type=Path,
        default=Path(__file__).resolve().parent.parent / ".state" / "recent_words.json",
        help="Path to the JSON history file.",
    )
    parser.add_argument(
        "--history-size",
        type=int,
        default=12,
        help="Number of recent words to avoid repeating when possible.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional seed for deterministic testing.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print the selected prompt as JSON.",
    )
    return parser.parse_args()


def load_rows(bank_path: Path) -> list[dict[str, str]]:
    with bank_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        rows = [row for row in reader if row.get("word")]
    if not rows:
        raise SystemExit(f"No usable rows found in {bank_path}")
    return rows


def load_recent(history_path: Path) -> list[str]:
    if not history_path.exists():
        return []
    try:
        data = json.loads(history_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    if isinstance(data, list):
        return [item for item in data if isinstance(item, str)]
    return []


def save_recent(history_path: Path, recent_words: list[str]) -> None:
    history_path.parent.mkdir(parents=True, exist_ok=True)
    history_path.write_text(
        json.dumps(recent_words, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def pick_row(
    rows: list[dict[str, str]],
    recent_words: list[str],
    history_size: int,
    seed: int | None,
) -> dict[str, str]:
    rng = random.Random(seed)
    blocked = set(recent_words[:history_size])
    candidates = [row for row in rows if row["word"] not in blocked] or rows
    return rng.choice(candidates)


def format_text(row: dict[str, str]) -> str:
    collocations = [item.strip() for item in row["collocations"].split("|") if item.strip()]
    lines = [
        f"Word: {row['word']}",
        f"Category: {row['category']}",
        f"Angle: {row['angle']}",
        "Suggested collocations:",
    ]
    lines.extend(f"- {item}" for item in collocations)
    return "\n".join(lines)


def main() -> None:
    args = parse_args()
    rows = load_rows(args.bank)
    recent_words = load_recent(args.history)
    row = pick_row(rows, recent_words, args.history_size, args.seed)

    updated_recent = [row["word"], *[word for word in recent_words if word != row["word"]]]
    save_recent(args.history, updated_recent[: args.history_size])

    if args.json:
        print(json.dumps(row, ensure_ascii=False, indent=2))
        return

    print(format_text(row))


if __name__ == "__main__":
    main()
