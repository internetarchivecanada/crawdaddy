"use strict";
(function () {
  const q = (new URLSearchParams(location.search).get("q") || "").trim();
  const box = document.getElementById("q");
  const status = document.getElementById("status");
  const out = document.getElementById("results");
  box.value = q;
  if (!q) return;
  const words = q.toLowerCase().match(/[a-z0-9']+/g) || [];
  if (!words.length) { status.textContent = "Type a word to search for."; return; }
  const el = (tag, text, cls) => {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  };
  const link = (text, url) => {
    const a = el("a", text);
    if (url.startsWith("https://archive.org/")) a.href = url;
    return a;
  };
  // the Internet Archive's plain text of the whole item; some items (single pictures) have none
  const textLink = (url, label) => {
    const a = link("Full text", url);
    a.setAttribute("aria-label", "Full text of the whole " + label + " item");
    return a;
  };
  status.textContent = "Searching…";
  fetch("data/search.json").then((r) => {
    if (!r.ok) throw new Error(r.status);
    return r.json();
  }).then((data) => {
    const arts = data.articles.filter((a) => {
      const hay = [a.t, a.b, a.p, a.k, a.s].join(" ").toLowerCase();
      return words.every((w) => hay.includes(w));
    });
    const pages = data.pages.filter((p) => {
      const hay = " " + p[3] + " ";
      return words.every((w) => hay.includes(" " + w + " "));
    });
    status.textContent = arts.length + " matching articles, " + pages.length + " matching scanned pages.";
    if (arts.length) {
      out.append(el("h2", "Articles"));
      const list = el("ul", "", "toc");
      arts.forEach((a) => {
        const li = el("li");
        const h = el("h3");
        h.append(link(a.t, a.u));
        li.append(el("p", a.i, "kicker"), h, el("p", a.s));
        if (a.x) {
          const more = el("p");
          more.append(textLink(a.x, a.i));
          li.append(more);
        }
        list.append(li);
      });
      out.append(list);
    }
    if (pages.length) {
      out.append(el("h2", "Scanned pages"));
      out.append(el("p", "A page link opens the scan. Full text opens the Internet Archive's machine-read text of the whole item, so search within it for your word."));
      const list = el("ul", "", "index");
      pages.slice(0, 300).forEach((p) => {
        const li = el("li");
        li.append(link(p[0] + ", scan page " + (p[1] + 1), p[2]));
        if (p[4]) li.append(" · ", textLink(p[4], p[0]));
        list.append(li);
      });
      out.append(list);
      if (pages.length > 300) out.append(el("p", "Showing the first 300 pages. Add a word to narrow the search."));
    }
  }).catch(() => { status.textContent = "Search could not load. Please try again."; });
})();
