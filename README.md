# Crawdaddy Explorer

## What it does

Read and search *Crawdaddy*, the American rock and roll magazine, from the issues and articles scanned at the
[Internet Archive](https://archive.org/). Browse by issue, topic, writer and person covered.

Live: <https://internetarchivecanada.github.io/crawdaddy/> (GitHub Pages; "serverless").
Tile: Wayback Machine Labs, <https://wayback-labs.sf.archive.org/>.

It indexes 3 full issues and 7 excerpts, not a complete run, and links the 48 microfilm issues (January 1975
to December 1978) in [`pub_feature`](https://archive.org/details/pub_feature). Those are access-restricted and kept out
of archive.org search, so only their addresses are used (`data/microfilm.json`).

## How it was built

```sh
python3 build/harvest.py   # archive.org: page text into raw/, covers
python3 build/ocr.py       # macOS only: a second OCR pass over the page images, into raw-ocr/
python3 build/build.py     # data/ + raw/ + raw-ocr/ -> docs/ (the published site)
```

- `data/items.json`: the archive.org items used.
- `data/articles/<item>.json`: the articles, people, topics and summaries. **Claude, an AI model, compiled these
  by reading the OCR text and page images in December 2026.** They can contain mistakes; correct them here and rebuild.
- `data/text-files.json`: the archive.org full-text file of each item, linked from search results.
- `data/aliases.tsv`: variant spelling of a name, tab, the name to use.
- `docs/data/search.json`: which words appear on which page. The magazine's text is not copied into this
  repository (`raw/` and `raw-ocr/` are ignored).

**Design.** After the 1970s covers: a tall yellow nameplate on dark red, condensed cover lines and a heavy rule.
Drawn in CSS with fonts on the reader's device; no artwork from the magazine other than the cover scans.

"Page text" in search results asks archive.org for one page's OCR text when clicked and shows it; none is stored here.

Python standard library only; plain HTML, CSS and JavaScript, no server, no third-party scripts.
Pages are published from `main`, folder `/docs`. The design follows
[nuclear-times](https://github.com/internetarchivecanada/nuclear-times).

Built by Claude (Anthropic), working in Claude Code at the direction of Mark Graham (Internet Archive).

## Run it on your Mac

```sh
python3 -m http.server -d docs 8766
```
