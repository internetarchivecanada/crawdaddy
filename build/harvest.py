#!/usr/bin/env python3
"""Fetch page text and covers for the items in data/items.json from archive.org.

Writes raw/ (not committed) and docs/img/covers/. Standard library only:  python3 build/harvest.py
"""
import json
import pathlib
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET  # nosec B405 - parses archive.org OCR files

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
UA = {"User-Agent": "crawdaddy-explorer-build"}


def get(url):
    if not url.startswith("https://"):
        raise ValueError("refusing non-https URL")
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:  # nosec B310
        return r.read()


def main():
    RAW.mkdir(exist_ok=True)
    covers = ROOT / "docs/img/covers"
    covers.mkdir(parents=True, exist_ok=True)
    for item in json.loads((ROOT / "data/items.json").read_text()):
        ident = item["id"]
        files = json.loads(get(f"https://archive.org/metadata/{ident}"))["files"]
        for k, name in enumerate(f["name"] for f in files if f["name"].endswith("_djvu.xml")):
            path = RAW / f"{ident}.{k}.txt"
            if path.exists():
                continue
            pages = ET.fromstring(get(f"https://archive.org/download/{ident}/{urllib.parse.quote(name)}"))  # nosec B314
            path.write_text("".join(
                f"\n=== LEAF {n} ===\n" + "\n".join(
                    " ".join(w.text or "" for w in line.findall(".//WORD")) for line in obj.findall(".//LINE")) + "\n"
                for n, obj in enumerate(pages.findall(".//OBJECT"))))
        cover = covers / f"{ident}.jpg"
        if item.get("cover") and not cover.exists():
            cover.write_bytes(get(item["cover"]))
        print(ident)


if __name__ == "__main__":
    main()
