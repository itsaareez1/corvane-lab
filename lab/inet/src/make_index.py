#!/usr/bin/env python3
"""Build the search engine's index from the generated sites.

The index stands for what a search engine's crawler collected: the
pages, documents and directory listings it found, with the date it
last fetched each one. Run after make_sites.py and make_repos.py.
"""
import html
import json
import os
import re
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
SITES = os.path.join(DATA, "sites")
CACHE = os.path.join(DATA, "cache")

CRAWLED = {  # host -> date the crawler last visited
    "www.corvane.example": "2027-01-11",
    "jobs.osint.test": "2027-01-15",
    "forum.osint.test": "2026-12-28",
    "code.osint.test": "2027-01-16",
    "carriers.corvane.example:8443": "2027-01-04",
}
SKIP = re.compile(r"(/blob/|\.git/|/api/|/wp-content/themes/|\.jpg$|"
                  r"robots\.txt$|security\.txt$|^/index\.html$)")


def html_doc(raw):
    m = re.search(r"<title>(.*?)</title>", raw, re.S)
    title = html.unescape(re.sub(r"\s+", " ", m.group(1)).strip()) if m \
        else ""
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S)
    body = re.sub(r"<title>.*?</title>", " ", body, flags=re.S)
    body = re.sub(r"</?(a|b|em|strong|code|span)\b[^>]*>", "", body)
    text = html.unescape(re.sub(r"<[^>]+>", " ", body))
    return title, re.sub(r"\s+", " ", text).strip()


def pdf_doc(path):
    raw = open(path, "rb").read().decode("cp1252")
    title = re.search(r"/Title \((.*?)\)", raw).group(1)
    parts = re.findall(r"\((.*?)\) Tj", raw)
    text = " ".join(p.replace("\\(", "(").replace("\\)", ")")
                    .replace("\\\\", "\\") for p in parts)
    return title, text


def docx_doc(path):
    with zipfile.ZipFile(path) as z:
        core = z.read("docProps/core.xml").decode()
        doc = z.read("word/document.xml").decode()
    title = re.search(r"<dc:title>(.*?)</dc:title>", core).group(1)
    text = " ".join(html.unescape(t) for t in
                    re.findall(r"<w:t[^>]*>(.*?)</w:t>", doc))
    return title, text


def entries():
    for base, is_cache in ((SITES, False), (CACHE, True)):
        for host in sorted(os.listdir(base)):
            root = os.path.join(base, host)
            shown = host.replace("_", ":")
            for d, _, files in os.walk(root):
                for f in sorted(files):
                    full = os.path.join(d, f)
                    rel = "/" + os.path.relpath(full, root)
                    if SKIP.search(rel) and rel != "/index.html":
                        continue
                    if rel == "/index.html" and host != "www.corvane.example":
                        continue
                    url_path = rel[:-len("index.html")] \
                        if rel.endswith("/index.html") or \
                        rel == "/index.html" else rel
                    if f.endswith(".pdf"):
                        title, text = pdf_doc(full)
                        ftype = "pdf"
                    elif f.endswith(".docx"):
                        title, text = docx_doc(full)
                        ftype = "docx"
                    elif f.endswith(".html"):
                        title, text = html_doc(open(full).read())
                        ftype = "html"
                    else:
                        continue
                    scheme = "https" if ":8443" in shown else "http"
                    yield {"url": f"{scheme}://{shown}{url_path}",
                           "host": shown.split(":")[0],
                           "title": title, "text": text,
                           "filetype": ftype,
                           "crawled": CRAWLED[shown],
                           "cache_only": is_cache,
                           "cache_file": os.path.relpath(full, DATA)}


if __name__ == "__main__":
    index = list(entries())
    with open(os.path.join(DATA, "search-index.json"), "w") as f:
        json.dump(index, f, indent=1)
    print(len(index), "documents indexed")
