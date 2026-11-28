"""Load G.R.S. Mead's 1921 Pistis Sophia.

Tried in this order:
1. data/chapters.json  (a saved copy)
2. data/mead.txt       (a text file you upload)
3. sacred-texts.com    (chapter pages)
4. archive.org         (plain text of a reprint)
"""
import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

DATA = Path(__file__).parent / "data"
CACHE = DATA / "chapters.json"
LOCAL = DATA / "mead.txt"

ST_BASE = "https://sacred-texts.com/chr/ps/"
ST_FIRST = ST_BASE + "ps005.htm"
IA_URL = (
    "https://archive.org/download/PistisSophia/"
    "Pistis-Sophia_djvu.txt"
)
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 14) "
        "AppleWebKit/537.36 Chrome/126 Mobile"
    )
}
MAX_PAGES = 260

NAV = {
    "sacred texts", "christianity", "gnosticism",
    "index", "previous", "next", "contents",
    "buy this book at amazon.com",
}

CH_RE = re.compile(r"^\s*CHAPTER\s+(\d+)\.?\s*$")
BOOK_RE = re.compile(
    r"^\W*(?:THE\s+|A\s+)?"
    r"(FIRST|SECOND|THIRD|FOURTH|FIFTH|SIXTH)"
    r"\s+BOOK\b",
    re.I,
)
BOOK_NUM = {
    "FIRST": 1, "SECOND": 2, "THIRD": 3,
    "FOURTH": 4, "FIFTH": 5, "SIXTH": 6,
}
END_PUNCT = ".!?:;'\"’”)]"


def _get(url):
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    return r.text


def _page_text(html):
    """Headings and paragraphs, stopping at footnotes."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    parts = []
    tags = ["h1", "h2", "h3", "h4", "p"]
    for el in soup.find_all(tags):
        txt = " ".join(el.get_text(" ").split())
        if not txt:
            continue
        if txt.lower() == "footnotes":
            break
        parts.append(txt)
    return "\n\n".join(parts)


def _next_url(html, url):
    soup = BeautifulSoup(html, "html.parser")
    for a in soup.find_all("a"):
        if a.get_text(strip=True).lower() != "next":
            continue
        href = a.get("href")
        if href:
            return urljoin(url, href)
    return None


def fetch_sacred_texts():
    url = ST_FIRST
    seen = set()
    pages = []
    while url and url not in seen:
        if len(pages) >= MAX_PAGES:
            break
        if not url.startswith(ST_BASE):
            break
        if url.rstrip("/").endswith("index.htm"):
            break
        seen.add(url)
        html = _get(url)
        pages.append(_page_text(html))
        url = _next_url(html, url)
        time.sleep(0.2)
    return "\n\n".join(pages)


def fetch_archive():
    return _get(IA_URL)


def _is_heading(p):
    return bool(CH_RE.match(p) or BOOK_RE.match(p))


def _joins(prev, p):
    """True if p continues a paragraph cut by a page."""
    if _is_heading(prev) or _is_heading(p):
        return False
    return not prev.rstrip().endswith(tuple(END_PUNCT))


def _prepare(text):
    text = text.replace("\r", "")
    lines = []
    for line in text.split("\n"):
        low = line.strip().lower()
        if "globalgrey" in low:
            continue
        if re.fullmatch(
            r"\d*\s*pistis sophia by g\.r\.s\. mead",
            low,
        ):
            continue
        lines.append(line)
    text = "\n".join(lines)
    # give headings blank lines around them
    text = re.sub(
        r"^[ \t]*(CHAPTER[ \t]+\d+\.?)[ \t]*$",
        r"\n\1\n", text, flags=re.M,
    )
    # remove Schwartze-Petermann marks like |105.
    text = re.sub(r"\|\s?\d+\.\s?", " ", text)
    return text


def clean_paragraphs(text):
    out = []
    for raw in re.split(r"\n\s*\n", _prepare(text)):
        p = " ".join(raw.split())
        low = p.lower()
        if not p or low in NAV:
            continue
        if re.fullmatch(r"p\.\s*\d+", p):
            continue
        if re.fullmatch(r"[\d\s]+", p):
            continue
        if "sacred-texts.com" in low:
            continue
        if low.startswith(("next:", "previous:")):
            continue
        if out and _joins(out[-1], p):
            out[-1] = out[-1] + " " + p
        else:
            out.append(p)
    return out


def parse_text(text):
    """Split text into chapters with book numbers."""
    chapters = []
    cur = None
    book = 1
    started = False
    for p in clean_paragraphs(text):
        m = CH_RE.match(p)
        if m:
            started = True
            cur = {
                "book": book,
                "chapter": int(m.group(1)),
                "paras": [],
            }
            chapters.append(cur)
            continue
        b = BOOK_RE.match(p)
        if b and started and len(p) < 60:
            book = BOOK_NUM[b.group(1).upper()]
            continue
        if cur is not None:
            cur["paras"].append(p)
    return _dedupe(chapters)


def _dedupe(chapters):
    best = {}
    order = []
    for ch in chapters:
        key = (ch["book"], ch["chapter"])
        size = sum(len(x) for x in ch["paras"])
        if key not in best:
            order.append(key)
            best[key] = (size, ch)
        elif size > best[key][0]:
            best[key] = (size, ch)
    out = [best[k][1] for k in order]
    return [c for c in out if c["paras"]]


def _save(chapters):
    try:
        DATA.mkdir(exist_ok=True)
        CACHE.write_text(
            json.dumps(chapters), encoding="utf-8"
        )
    except OSError:
        pass


def load_chapters():
    """Return (chapters, source name)."""
    if CACHE.exists():
        data = json.loads(
            CACHE.read_text(encoding="utf-8")
        )
        return data, "saved copy (data/chapters.json)"
    if LOCAL.exists():
        text = LOCAL.read_text(
            encoding="utf-8", errors="replace"
        )
        chs = parse_text(text)
        if chs:
            _save(chs)
            return chs, "your file (data/mead.txt)"
    errors = []
    tries = [
        ("sacred-texts.com", fetch_sacred_texts),
        ("archive.org", fetch_archive),
    ]
    for name, fn in tries:
        try:
            chs = parse_text(fn())
        except Exception as e:  # noqa: BLE001
            errors.append(f"{name}: {e}")
            continue
        if len(chs) >= 50:
            _save(chs)
            return chs, name
        errors.append(f"{name}: only {len(chs)} chapters")
    raise RuntimeError(" | ".join(errors))
