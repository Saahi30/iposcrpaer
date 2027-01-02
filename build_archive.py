#!/usr/bin/env python3
"""Write web/data/archive.json: one compact row per IPO detail file.

ipos.json only carries open and upcoming IPOs, so an issue disappears from it
once it closes. ShareSaathi reads this file to keep those IPO pages listed.
"""
from __future__ import annotations

import json
from pathlib import Path

DETAILS = Path("web/data/details")
OUT = Path("web/data/archive.json")


def main() -> None:
    rows = []
    for path in DETAILS.glob("*.json"):
        overview = json.loads(path.read_text(encoding="utf-8")).get("overview") or {}
        dates = overview.get("dates") or {}
        if not overview.get("name") or not dates.get("close"):
            continue
        rows.append({
            "slug": path.stem,
            "name": overview["name"],
            "type": "sme" if overview.get("type") == "sme" else "mainboard",
            "open": dates.get("open"),
            "close": dates["close"],
            "listing": dates.get("listing"),
            "band": (overview.get("priceBand") or {}).get("display"),
        })
    rows.sort(key=lambda r: r["slug"])
    rows.sort(key=lambda r: r["close"], reverse=True)
    lines = ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows)
    OUT.write_text(f"[\n{lines}\n]\n", encoding="utf-8")
    print(f"Wrote {OUT} ({len(rows)} IPOs)")


if __name__ == "__main__":
    main()
