#!/usr/bin/env python3
"""A second OCR pass over the page images of the items in data/items.json (macOS only).

    python3 build/ocr.py [work_dir]

Downloads the page images from archive.org, reads them with macOS Vision (build/ocr.swift)
and writes raw-ocr/ (not committed), in the same form as raw/. build.py adds these words to
the page search. Restricted items are skipped. Images already in work_dir are not fetched again.
"""
import io
import json
import pathlib
import subprocess  # nosec B404 - runs swiftc and the program built from ocr.swift
import sys
import tempfile
import urllib.parse
import zipfile

from harvest import ROOT, get

OUT = ROOT / "raw-ocr"


def fetch(ident, dl):
    """Page images as dl/<item>/<file number>/<leaf>.<type>."""
    meta = json.loads(get(f"https://archive.org/metadata/{ident}"))
    if meta["metadata"].get("access-restricted-item"):
        print(ident, "restricted, skipped")
        return
    names = [f["name"] for f in meta["files"]]
    url = f"https://archive.org/download/{ident}/"
    # file numbers follow the order of the _djvu.xml files, as in harvest.py
    xml = [n for n in names if n.endswith("_djvu.xml")]
    zips = [n for n in names if n.endswith("_jp2.zip")]
    for name in zips:
        folder = dl / ident / str(xml.index(name[:-len("_jp2.zip")] + "_djvu.xml"))
        if folder.exists():
            continue
        with zipfile.ZipFile(io.BytesIO(get(url + urllib.parse.quote(name)))) as z:
            folder.mkdir(parents=True)
            for leaf, member in enumerate(sorted(m for m in z.namelist() if m.endswith(".jp2"))):
                (folder / f"{leaf:04d}.jp2").write_bytes(z.read(member))
    folder = dl / ident / "0"
    if not zips and not folder.exists():  # items that are single pictures
        pictures = sorted(f["name"] for f in meta["files"] if f.get("source") == "original"
                          and f["name"].lower().endswith((".png", ".jpg", ".jpeg")) and "thumb" not in f["name"])
        folder.mkdir(parents=True)
        for leaf, name in enumerate(pictures):
            (folder / f"{leaf:04d}{pathlib.Path(name).suffix.lower()}").write_bytes(get(url + urllib.parse.quote(name)))


def main():
    work = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()).resolve()
    dl, text, program = work / "dl", work / "out", work / "ocr"
    idents = [i["id"] for i in json.loads((ROOT / "data/items.json").read_text())]
    for ident in idents:
        fetch(ident, dl)
        print(ident, flush=True)
    subprocess.run(["swiftc", "-O", str(ROOT / "build/ocr.swift"), "-o", str(program)], check=True)  # nosec B603 B607
    subprocess.run([str(program), str(dl), str(text)], check=True)  # nosec B603
    OUT.mkdir(exist_ok=True)
    for ident in idents:
        for folder in sorted((text / ident).glob("*")):
            (OUT / f"{ident}.{folder.name}.txt").write_text("".join(
                f"\n=== LEAF {int(p.stem)} ===\n{p.read_text()}\n" for p in sorted(folder.glob("*.txt"))))


if __name__ == "__main__":
    main()
