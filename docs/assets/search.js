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
  // One page's machine-read text, fetched from the Internet Archive only when asked for. Nothing is stored here.
  async function pageText(textUrl, leaf) {
    const [, , , , ident, ...rest] = textUrl.split("/");  // some files sit in a folder of the item
    const meta = await (await fetch("https://archive.org/metadata/" + ident)).json();
    if (!/^[a-z0-9-]+(\.[a-z0-9-]+)*\.archive\.org$/.test(meta.server)) throw new Error("unexpected server");
    const path = meta.dir + "/" + decodeURIComponent(rest.join("/")).replace(/\.txt$/, ".xml");
    const r = await fetch("https://" + meta.server + "/BookReader/BookReaderGetTextWrapper.php?" +
      new URLSearchParams({ path: path, page: leaf }));
    if (!r.ok) throw new Error(r.status);
    // the reply is a function call around a list of paragraphs: read the list as data, never run it
    const body = await r.text();
    return JSON.parse(body.slice(body.indexOf("(") + 1, body.lastIndexOf(")"))).map((p) => String(p[0]));
  }
  // a paragraph with the searched words marked
  const marked = (text) => {
    const node = el("p");
    text.split(/([A-Za-z0-9']+)/).forEach((part) => {
      node.append(words.includes(part.toLowerCase()) ? el("mark", part) : part);
    });
    return node;
  };
  const viewer = (li, p) => {
    const label = p[0] + ", scan page " + (p[1] + 1);
    const button = el("button", "Page text", "linkish");
    button.type = "button";
    button.setAttribute("aria-expanded", "false");
    button.setAttribute("aria-label", "Page text of " + label);
    const box = el("div", "", "pagetext");
    box.hidden = true;
    box.setAttribute("role", "region");
    box.setAttribute("aria-label", "Text of " + label);
    const note = el("p");
    note.setAttribute("role", "status");
    box.append(note);
    let loaded = false;
    button.addEventListener("click", () => {
      box.hidden = !box.hidden;
      button.setAttribute("aria-expanded", String(!box.hidden));
      li.classList.toggle("open", !box.hidden);
      if (box.hidden || loaded) return;
      loaded = true;
      note.textContent = "Fetching from the Internet Archive…";
      pageText(p[4], p[1]).then((paragraphs) => {
        note.textContent = paragraphs.length
          ? "Machine-read text of the whole page, from the Internet Archive. It can contain errors and mix neighbouring columns."
          : "The Internet Archive has no text for this page.";
        box.append(...paragraphs.map(marked));
      }).catch(() => {
        loaded = false;
        note.textContent = "The page text could not be fetched. Close and open it to try again.";
      });
    });
    li.append(" · ", button);
    li.append(box);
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
      out.append(el("p", "A page link opens the scan. Page text shows that page's words here. Full text opens the Internet Archive's machine-read text of the whole item, so search within it for your word."));
      const list = el("ul", "", "found");
      pages.slice(0, 300).forEach((p) => {
        const li = el("li");
        li.append(link(p[0] + ", scan page " + (p[1] + 1), p[2]));
        if (p[4]) {
          viewer(li, p);
          li.insertBefore(document.createTextNode(" · "), li.lastChild);
          li.insertBefore(textLink(p[4], p[0]), li.lastChild);
        }
        list.append(li);
      });
      out.append(list);
      if (pages.length > 300) out.append(el("p", "Showing the first 300 pages. Add a word to narrow the search."));
    }
  }).catch(() => { status.textContent = "Search could not load. Please try again."; });
})();
