#!/usr/bin/env python3
"""Save TSV vocab notes from a speaking round.

Google Sheets targets are appended through gws. Other target links are recorded
with the local TSV output so the skill can still be shared without private IDs.

Usage (preferred - pass TSV via a temp file):
    python3 scripts/append_notes_to_sheet.py --tsv-file /tmp/notes.tsv

Usage (read from stdin):
    python3 scripts/append_notes_to_sheet.py --tsv-file -

Usage (override target link):
    python3 scripts/append_notes_to_sheet.py --tsv-file /tmp/notes.tsv --target-url "https://docs.google.com/spreadsheets/d/..."

TSV format (no header):
    feel burned out<TAB>精疲力竭
    run on empty<TAB>油尽灯枯
"""

from __future__ import annotations

import argparse
from datetime import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = SKILL_DIR / "assets" / "user_config.json"
STATE_NOTES_DIR = SKILL_DIR / ".state" / "notes"
GOOGLE_SHEETS_RE = re.compile(r"https?://docs\.google\.com/spreadsheets/d/([^/?#]+)")


def load_config() -> dict[str, object]:
    if not CONFIG_PATH.exists():
        return {}
    data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        sys.exit(f"[append_notes] Config must be a JSON object: {CONFIG_PATH}")
    return data


def extract_google_sheet_id(target_url: str) -> str | None:
    target = target_url.strip()
    if not target:
        return None
    match = GOOGLE_SHEETS_RE.search(target)
    if match:
        return match.group(1)
    if "/" not in target and len(target) > 20:
        return target
    return None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Save speaking-round TSV notes and append to Google Sheets when configured."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--tsv-file",
        metavar="PATH",
        help="Path to a TSV file (expression<TAB>中文释义). Use '-' for stdin.",
    )
    group.add_argument(
        "--tsv",
        metavar="TEXT",
        help="Inline TSV text with real tab characters between columns.",
    )
    parser.add_argument(
        "--sheet-id",
        default=None,
        help="Google Sheets ID. Overrides config and target URL parsing.",
    )
    parser.add_argument(
        "--target-url",
        default=None,
        help="User's notes destination URL. Google Sheets URLs are appended automatically.",
    )
    parser.add_argument(
        "--save-dir",
        type=Path,
        default=STATE_NOTES_DIR,
        help="Directory for local TSV copies.",
    )
    return parser.parse_args()


def read_tsv_text(args: argparse.Namespace) -> str:
    if args.tsv is not None:
        return args.tsv
    if args.tsv_file == "-":
        return sys.stdin.read()
    path = Path(args.tsv_file)
    if not path.exists():
        sys.exit(f"[append_notes] TSV file not found: {path}")
    return path.read_text(encoding="utf-8")


def parse_tsv(tsv_text: str) -> list[list[str]]:
    """Return [[expression, meaning], ...] from a TSV block."""
    rows: list[list[str]] = []
    for line in tsv_text.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split("\t", 1)
        if len(parts) == 2:
            rows.append([parts[0].strip(), parts[1].strip()])
        else:
            rows.append([parts[0].strip(), ""])
    return rows


def append_rows(sheet_id: str, rows: list[list[str]]) -> None:
    json_values = json.dumps(rows, ensure_ascii=False)
    cmd = [
        "gws", "sheets", "+append",
        "--spreadsheet", sheet_id,
        "--json-values", json_values,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"[append_notes] gws error:\n{result.stderr}", file=sys.stderr)
        sys.exit(result.returncode)
    print(f"[append_notes] Appended {len(rows)} row(s) successfully.")


def save_local_copy(rows: list[list[str]], target_url: str, save_dir: Path) -> Path:
    save_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = save_dir / f"speaking_notes_{stamp}.tsv"
    lines = [f"{row[0]}\t{row[1]}" for row in rows]
    if target_url:
        lines.insert(0, f"# target_url\t{target_url}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main() -> None:
    args = parse_args()
    config = load_config()
    target_url = args.target_url or str(config.get("notes_target_url", "") or "")
    sheet_id = args.sheet_id or extract_google_sheet_id(target_url)
    tsv_text = read_tsv_text(args)
    rows = parse_tsv(tsv_text)
    if not rows:
        print("[append_notes] No valid TSV rows found - nothing to save.")
        return
    local_path = save_local_copy(rows, target_url, args.save_dir)
    if sheet_id:
        append_rows(sheet_id, rows)
        print(f"[append_notes] Local copy: {local_path}")
        print(f"[append_notes] Target: https://docs.google.com/spreadsheets/d/{sheet_id}/edit")
        return
    print(f"[append_notes] Saved {len(rows)} row(s) locally: {local_path}")
    if target_url:
        print("[append_notes] Target URL is not a Google Sheets URL; automatic append was skipped.")


if __name__ == "__main__":
    main()
