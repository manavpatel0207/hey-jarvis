#!/usr/bin/env python3
"""
Hey Jarvis V3 - Browser agent

Jarvis browses by itself, read-only and safely:
  research best laptop under 60000   -> top results with links
  read example.com                   -> page title + summary text
  compare iphone vs samsung          -> top results for both, side by side

Safety rules:
- Only http/https pages are fetched.
- Jarvis never logs in, never submits forms, never pays.
- Buying, booking or sending anything always needs the Boss.
- Every fetch has a timeout and a size limit.
"""
import html
import re
import urllib.parse
import urllib.request

MAX_BYTES = 400_000
TIMEOUT = 15
HEADERS = {"User-Agent": "HeyJarvis/3.0 (personal assistant)"}


def _fetch(url):
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        raw = response.read(MAX_BYTES)
        charset = response.headers.get_content_charset() or "utf-8"
    return raw.decode(charset, errors="replace")


def _clean(text):
    text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def search_web(query, limit=5):
    """Return [{title, url, snippet}] from a public search page."""
    url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote_plus(query)
    page = _fetch(url)
    results = []
    for match in re.finditer(
            r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', page, re.S):
        link, title = match.group(1), _clean(match.group(2))
        if "uddg=" in link:
            link = urllib.parse.unquote(link.split("uddg=")[1].split("&")[0])
        if title and link.startswith("http"):
            results.append({"title": title, "url": link, "snippet": ""})
        if len(results) >= limit:
            break
    snippets = re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', page, re.S)
    for result, snippet in zip(results, snippets):
        result["snippet"] = _clean(snippet)[:220]
    return results


def read_page(url):
    """Return (title, summary_text) for a public page."""
    page = _fetch(url)
    title_match = re.search(r"<title[^>]*>(.*?)</title>", page, re.S | re.I)
    title = _clean(title_match.group(1)) if title_match else url
    text = _clean(page)
    if title and text.startswith(title):
        text = text[len(title):].strip()
    return title, text[:900]


def research(topic, limit=5):
    results = search_web(topic, limit)
    if not results:
        return f"Boss, '{topic}' par kuch mila nahi. Internet check karo."
    lines = [f"Boss, '{topic}' par top results:"]
    for i, r in enumerate(results, 1):
        lines.append(f"{i}. {r['title']}")
        if r["snippet"]:
            lines.append(f"   {r['snippet']}")
        lines.append(f"   {r['url']}")
    return "\n".join(lines)


def compare(left, right):
    parts = [f"Boss, comparison ready hai: {left} vs {right}", ""]
    for name in (left, right):
        results = search_web(name, 3)
        parts.append(f"--- {name} ---")
        if results:
            for r in results:
                parts.append(f"- {r['title']}")
                if r["snippet"]:
                    parts.append(f"  {r['snippet']}")
        else:
            parts.append("- kuch mila nahi")
        parts.append("")
    parts.append("Boliye Boss, kis par aur detail chahiye?")
    return "\n".join(parts)
