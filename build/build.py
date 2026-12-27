#!/usr/bin/env python3
"""Generate the static site in docs/ from data/ (and raw/ for the page-text search).

    python3 build/build.py

data/items.json        one record per archive.org item
data/articles/*.json   one record per item: cover line, articles, masthead
data/aliases.tsv       variant name <tab> name to use
data/text-files.json   archive.org's full-text files of each item, numbered as in raw/ (linked, not copied)
data/microfilm.json    identifiers of the microfilm issues (restricted: linked, never read or indexed)
"""
import datetime
import html
import json
import pathlib
import re
import shutil
import unicodedata
import zoneinfo
from collections import defaultdict
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
BASE = "https://internetarchivecanada.github.io/crawdaddy/"
TITLE = "Crawdaddy Explorer"
DESC = ("Read and search Crawdaddy, the American rock and roll magazine, from the issues and articles "
        "scanned at the Internet Archive.")
A11Y_FILE = ROOT / "data/accessibility.txt"
MONTHS = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]
CATEGORIES = ["Features", "Interviews", "Music", "Record Reviews", "Film & TV", "Books", "Politics",
              "Humor & Comics", "Columns", "Letters", "News & Gossip", "Other"]
def E(s):
    return html.escape(str(s), quote=True)


def slug(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", text.replace("'", "")).strip("-") or "x"


def plural(n, word):
    return f"{n:,} {word if n == 1 else word + 's'}"


def surname(name):
    parts = [p for p in re.sub(r",? (Jr\.?|Sr\.?|III|II|IV)$", "", name).split() if p]
    return (parts[-1] if parts else name).lower(), name.lower()


# ---------------------------------------------------------------- data
def load():
    aliases = {}
    path = ROOT / "data/aliases.tsv"
    if path.exists():
        for line in path.read_text().splitlines():
            if line and not line.startswith("#"):
                old, new = line.split("\t")
                aliases[old] = new

    def names(values):
        return list(dict.fromkeys(aliases.get(v.strip(), v.strip()) for v in values if v.strip()))

    items = []
    for it in json.loads((ROOT / "data/items.json").read_text()):
        ident = it["id"]
        # identifiers go into file names and addresses: stop on anything unexpected
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", ident):
            raise SystemExit(f"unexpected identifier: {ident}")
        rec = json.loads((ROOT / "data/articles" / f"{ident}.json").read_text())
        date = rec.get("label_date", "").strip()
        m = re.search(r"(19\d\d)", date)
        month = next((n for n, name in enumerate(MONTHS) if name and name in date), 0)
        item = {"id": ident, "slug": slug(ident), "label": date or "Undated",
                "sort": (int(m[1]) if m else 9999, month, ident),
                "kind": rec.get("kind", "excerpt"), "cover": rec.get("cover", ""),
                "about": rec.get("about", ""), "note": rec.get("note", ""),
                "masthead": [(names([x["name"]])[0], x.get("role", "")) for x in rec.get("masthead", [])
                             if x.get("name", "").strip()],
                "has_cover": (DOCS / "img/covers" / f"{ident}.jpg").exists(), "articles": []}
        for a in rec["articles"]:
            item["articles"].append({
                "title": a["title"].strip(), "authors": names(a.get("authors", [])),
                "category": a["category"] if a["category"] in CATEGORIES else "Other",
                "leaf": int(a.get("leaf", 0)), "file": int(a.get("file", 0)),
                "topics": names(a.get("topics", [])), "people": names(a.get("people", [])),
                "summary": a.get("summary", ""), "item": item})
        item["articles"].sort(key=lambda a: (a["file"], a["leaf"]))
        if not item["cover"]:  # excerpts without a cover take their first article's title
            item["cover"] = item["articles"][0]["title"] if item["articles"] else "Excerpt"
        items.append(item)
    return sorted(items, key=lambda i: i["sort"])


def scan_url(item, leaf, file=0):
    """A page in the archive.org reader. Single images and multi-file items open at the item."""
    base = f"https://archive.org/details/{item['id']}"
    if item["id"].startswith("john-lennon"):
        return base
    if item["id"] == "nsia-Crawdaddy":
        return f"{base}/{quote(f'Crawdaddy {file + 1:02d}')}/page/n{leaf}/mode/1up"
    return f"{base}/page/n{leaf}/mode/1up"


# ---------------------------------------------------------------- html
def built_at():
    now = datetime.datetime.now(zoneinfo.ZoneInfo("America/Los_Angeles"))
    return (f'<time datetime="{now.isoformat(timespec="minutes")}">{MONTHS[now.month]} {now.day}, {now.year}, '
            f'{now.strftime("%-I:%M %p %Z")}</time>')


STAMP = built_at()
NAV = [("issues.html", "Issues"), ("topics.html", "Topics"), ("people.html", "People"),
       ("writers.html", "Writers"), ("search.html", "Search"), ("about.html", "About")]
written = []


def page(path, title, body, *, here="", script="", front=False, connect=""):
    rel = "../" * path.count("/")
    current = ' aria-current="page"'
    nav = "".join(f'<a href="{rel}{h}"{current if h == here else ""}>{t}</a>' for h, t in NAV)
    full = title if title == TITLE else f"{title} · {TITLE}"
    a11y = f"<p>{E(A11Y_FILE.read_text().strip())}</p>" if A11Y_FILE.exists() else ""
    brand = "" if front else f'<a class="nameplate small" href="{rel}index.html">Crawdaddy <span>Explorer</span></a>'
    js = f'<script src="{rel}{script}" defer></script>' if script else ""
    out = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'{connect}; form-action 'self'; base-uri 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{E(full)}</title>
<meta name="description" content="{E(DESC)}">
<link rel="icon" href="{rel}img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{rel}assets/style.css">
{js}
</head>
<body data-root="{rel}">
<a class="skip" href="#main">Skip to content</a>
<header class="top">
<div class="wrap">
<a class="ia" href="https://archive.org/"><img src="{rel}img/internet-archive.png" alt="Internet Archive" width="34" height="34"></a>
{brand}
<nav aria-label="Site">{nav}</nav>
</div>
</header>
<main id="main" class="wrap">
{body}
</main>
<footer>
<div class="wrap">
<p>A Wayback Machine Labs experiment, Internet Archive. Not published by or affiliated with Crawdaddy or the owners of its name.</p>
<p>Scans from items at the <a href="https://archive.org/">Internet Archive</a>. Made by Claude at the direction of Mark Graham and inspired by former Crawdaddy editor Greg Mitchell; <a href="{rel}about.html">how it was made</a>.</p>
<p>Feedback? <a href="mailto:info@archive.org?subject={quote(TITLE)}">Email us</a></p>
{a11y}<p>Last updated {STAMP}</p>
</div>
</footer>
</body>
</html>
"""
    target = DOCS / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(out)
    written.append(path)


def card(item, rel=""):
    what = "Full issue" if item["kind"] == "issue" else "Excerpt"
    img = (f'<img src="{rel}img/covers/{item["id"]}.jpg" alt="" loading="lazy">' if item["has_cover"]
           else '<span class="nocover">No cover</span>')
    return (f'<li><a href="{rel}issues/{item["slug"]}.html">{img}<span class="when">{E(item["label"])}</span>'
            f'<span class="line">{E(item["cover"])}</span><span class="tag">{what}</span></a></li>')


def microfilm():
    """The microfilm issues, linked by year. Only their addresses are used, none of their content."""
    years = defaultdict(list)
    for ident in json.loads((ROOT / "data/microfilm.json").read_text()):
        m = re.fullmatch(r"sim_feature_(19\d\d)-(0[1-9]|1[0-2])(_\d+)?", ident)
        if not m:
            raise SystemExit(f"unexpected identifier: {ident}")
        years[m[1]].append((int(m[2]), ident))
    rows = "".join(
        f'<h3>{year}</h3><ul class="months">' + "".join(
            f'<li><a href="https://archive.org/details/{ident}" aria-label="{MONTHS[n]} {year}">{MONTHS[n]}</a></li>'
            for n, ident in sorted(found)) + "</ul>"
        for year, found in sorted(years.items()))
    count = sum(len(f) for f in years.values())
    return count, (f'<h2 id="microfilm">On microfilm</h2><p class="dek">{count} issues, every month from January 1975 '
                   'to December 1978, at the Internet Archive. Access is restricted to readers with print disabilities, '
                   f'so their articles are not listed or searched here.</p>{rows}')


def links(values, folder, rel):
    return ", ".join(f'<a href="{rel}{folder}/{slug(v)}.html">{E(v)}</a>' for v in values)


def entry(a, rel, show_issue=True, level=3):
    item = a["item"]
    where = f'<a href="{rel}issues/{item["slug"]}.html">{E(item["label"])}</a> · ' if show_issue else ""
    by = f' <span class="by">by {links(a["authors"], "writers", rel)}</span>' if a["authors"] else ""
    topics = f'<p class="tags">{links(a["topics"], "topics", rel)}</p>' if a["topics"] else ""
    return (f'<li><p class="kicker">{where}{E(a["category"])}</p>'
            f'<h{level}><a href="{E(scan_url(item, a["leaf"], a["file"]))}">{E(a["title"])}</a></h{level}>'
            f'<p>{E(a["summary"])}{by}</p>{topics}</li>')


def group_pages(folder, title, intro, groups, here, key):
    names = sorted(groups, key=key)
    rows = "".join(f'<li><a href="{folder}/{slug(n)}.html">{E(n)}</a> <span>{len(groups[n])}</span></li>'
                   for n in names)
    page(f"{folder}.html", title, f'<h1>{title}</h1><p class="dek">{intro}</p><ul class="index">{rows}</ul>', here=here)
    for n in names:
        arts = "".join(entry(a, "../", level=2) for a in groups[n])
        page(f"{folder}/{slug(n)}.html", n,
             f'<h1>{E(n)}</h1><p class="dek">{plural(len(groups[n]), "article")}</p><ul class="toc">{arts}</ul>', here=here)


def text_url(item, file=0):
    """archive.org's plain text of a whole item (or of one file of it), if it has one."""
    names = json.loads((ROOT / "data/text-files.json").read_text()).get(item["id"], [])
    return f"https://archive.org/download/{item['id']}/{quote(names[file])}" if file < len(names) else ""


def search_data(items):
    """One record per article, and for each scanned page the set of words on it (not the text)."""
    articles = [{"t": a["title"], "b": ", ".join(a["authors"]), "p": ", ".join(a["people"]),
                 "k": ", ".join(a["topics"]), "s": a["summary"], "i": i["label"],
                 "u": scan_url(i, a["leaf"], a["file"]), "x": text_url(i, a["file"])} for i in items for a in i["articles"]]
    pages = []
    for i in items:
        # raw/ (archive.org's OCR) and raw-ocr/ (ours), each <item>.<file number>.txt; a page has the words of both
        found = defaultdict(set)
        for folder in ("raw", "raw-ocr"):
            for path in (ROOT / folder).glob(f"{i['id']}.*.txt"):
                file = int(path.suffixes[-2][1:])
                parts = re.split(r"=== LEAF (\d+) ===", path.read_text())
                for leaf, text in zip(parts[1::2], parts[2::2]):
                    found[file, int(leaf)].update(re.findall(r"[a-z0-9']+", text.lower()))
        for (file, leaf), words in sorted(found.items()):
            if words:
                pages.append([i["label"], leaf, scan_url(i, leaf, file), " ".join(sorted(words)), text_url(i, file)])
    return {"articles": articles, "pages": pages}


def main():
    items = load()
    for folder in ("issues", "topics", "people", "writers"):
        shutil.rmtree(DOCS / folder, ignore_errors=True)
    topics, people, writers = defaultdict(list), defaultdict(list), defaultdict(list)
    for i in items:
        for a in i["articles"]:
            for t in a["topics"]:
                topics[t].append(a)
            for p in a["people"]:
                people[p].append(a)
            for w in a["authors"]:
                writers[w].append(a)
    full = [i for i in items if i["kind"] == "issue"]
    total = sum(len(i["articles"]) for i in items)

    reels, reels_html = microfilm()

    front = f"""<div class="cover">
<p class="strap">The original magazine of rock, at the Internet Archive</p>
<h1 class="nameplate">Crawdaddy <span>Explorer</span></h1>
<p class="dek">{E(DESC)}</p>
<p class="counts">{plural(len(full), "full issue")} · {plural(len(items) - len(full), "excerpt")} · {plural(total, "article")} · <a href="#microfilm">{reels} issues on microfilm</a></p>
<form class="find" action="search.html" method="get" role="search">
<label for="q">Search the magazine</label><span><input id="q" name="q" type="search" autocomplete="off"><button>Search</button></span></form>
</div>
<h2>On the newsstand</h2>
<ul class="rack">{"".join(card(i) for i in items)}</ul>
<p class="dek">Founded by Paul Williams in 1966. The articles here come from the items anyone can read, not a complete run.
<a href="about.html">What is missing</a>.</p>
{reels_html}"""
    page("index.html", TITLE, front, front=True)
    page("issues.html", "Issues", f'<h1>Issues</h1><p class="dek">Oldest first.</p><ul class="rack">'
         f'{"".join(card(i) for i in items)}</ul>{reels_html}', here="issues.html")

    for i in items:
        img = (f'<img src="../img/covers/{i["id"]}.jpg" alt="Cover or first page of the {E(i["label"])} item">'
               if i["has_cover"] else "")
        note = f'<p class="note">{E(i["note"])}</p>' if i["note"] else ""
        staff = "".join(f"<li>{E(n)} <span>{E(r)}</span></li>" for n, r in i["masthead"])
        staff = f"<h2>Staff box</h2><ul class=\"staff\">{staff}</ul>" if staff else ""
        arts = "".join(entry(a, "../", show_issue=False) for a in i["articles"])
        page(f"issues/{i['slug']}.html", f"{i['label']}: {i['cover']}"[:90], f"""<div class="issue">
<div>{img}<p><a class="button" href="{E(scan_url(i, 0))}">Read the scan</a></p></div>
<div><p class="kicker">{E(i["label"])} · {"Full issue" if i["kind"] == "issue" else "Excerpt"}</p>
<h1>{E(i["cover"])}</h1><p class="dek">{E(i["about"])}</p>{note}
<h2>In this {"issue" if i["kind"] == "issue" else "excerpt"}</h2><ul class="toc">{arts}</ul>{staff}</div></div>""",
             here="issues.html")

    group_pages("topics", "Topics", "What the articles are about.", topics, "topics.html", str.lower)
    group_pages("people", "People", "People and bands the articles cover.", people, "people.html", surname)
    group_pages("writers", "Writers", "Bylines, as printed.", writers, "writers.html", surname)

    page("search.html", "Search", """<h1>Search</h1>
<form class="find" action="search.html" method="get" role="search">
<label for="q">Words to find in article details and scanned pages</label><span><input id="q" name="q" type="search" autocomplete="off"><button>Search</button></span></form>
<p id="status" role="status"></p>
<noscript><p>Search needs JavaScript. The <a href="topics.html">topics</a> and <a href="people.html">people</a> lists work without it.</p></noscript>
<div id="results"></div>""", here="search.html", script="assets/search.js",
         connect=" https://archive.org https://*.archive.org")

    held = "".join(f'<li><a href="https://archive.org/details/{i["id"]}">{E(i["label"])}: {E(i["cover"])}</a> '
                   f'({"full issue" if i["kind"] == "issue" else "excerpt"})</li>' for i in items)
    page("about.html", "About", f"""<div class="prose"><h1>About</h1>
<h2>The magazine</h2>
<p><i>Crawdaddy</i> was an American magazine of rock music, started by Paul Williams in 1966, before <i>Rolling Stone</i> and <i>Creem</i>. Williams left in 1968. It paused in 1969, came back in 1970, grew into a national monthly covering film, politics and comedy as well as music, and became <i>Feature</i> in 1979, which lasted three issues. Williams revived the name as his own magazine from 1993 to 2003.</p>
<h2>The project</h2>
<p>Made so that anyone can browse and search what is scanned of the magazine. It is an experiment from Wayback Machine Labs.</p>
<h2>Sources</h2>
<p>These public items at the Internet Archive, uploaded by various people:</p><ul>{held}</ul>
<h2>What is missing</h2>
<p>The articles, topics and search here cover only the items listed above. The Internet Archive also has {reels} issues in its <a href="https://archive.org/details/pub_feature">microfilm collection for Crawdaddy</a>, <a href="issues.html#microfilm">every month from January 1975 to December 1978</a>. Access to them is restricted to readers with print disabilities, so their text is not read or indexed here. They do not appear in archive.org search, which is why an earlier version of this page said none were visible. We found no microfilm issues from 1979 or from before 1975. A second upload of the January 1978 issue is left out. The book <a href="https://archive.org/details/veryseventies00pete"><i>Very Seventies</i></a> gathers writing from the magazine and can be borrowed.</p>
<h2>How it was made</h2>
<p>Claude, an AI model, read the machine-read text and page images in December 2026 and listed the articles, topics, people and summaries. It can make mistakes, and machine reading of old type is imperfect, so check the scan. The search uses two machine readings of each page, the Internet Archive's and a second one made for this site. The pages are plain HTML, CSS and JavaScript, generated with Python. The search looks up which words appear on which page; the magazine's text is not stored in this site; "Page text" on a search result fetches that one page from the Internet Archive when you ask for it. Cover images are from the scans; the rights to the magazine stay with their owners.</p></div>""",
         here="about.html")

    page("404.html", "Page not found", f'<h1>Page not found</h1><p><a href="{BASE}">Go to the front page</a></p>')
    (DOCS / "data").mkdir(exist_ok=True)
    (DOCS / "data/search.json").write_text(json.dumps(search_data(items), separators=(",", ":")))
    (DOCS / "img/favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" fill="#6d0f14"/>'
        '<text x="16" y="24" font-family="Georgia,serif" font-size="24" font-weight="bold" text-anchor="middle" fill="#ffd22e">C</text></svg>')
    (DOCS / ".nojekyll").write_text("")
    (DOCS / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{BASE}{p}</loc></url>\n" for p in written if p != "404.html") + "</urlset>\n")
    print(f"{len(items)} items, {total} articles, {len(written)} pages")


if __name__ == "__main__":
    main()
