#!/usr/bin/env python3
"""Convert a Google Takeout Gemini Apps activity export to Markdown.

Free companion to Keepsake. Standard library only; runs locally, uploads
nothing.

Usage:
  python3 takeout-to-markdown.py <MyActivity.json|MyActivity.html|folder> [output-folder]

In Takeout, chats live under My Activity -> Gemini Apps (the separate
"Gemini" entry is Gems/Scheduled Actions, not chats). JSON is recommended;
HTML (English) also works. Output: one Markdown file per conversation when
the export carries a conversation URL, otherwise one file per day, in the
same frontmatter/turn format Keepsake writes. Media files sitting beside
the export are copied to _attachments/ and linked when referenced.
"""
import html as html_mod
import json
import re
import shutil
import sys
from collections import defaultdict
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

MEDIA_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".mov",
              ".mp3", ".wav", ".m4a", ".ogg", ".pdf"}


class HtmlToMarkdown(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.href, self.in_pre = [], None, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("p", "div", "h1", "h2", "h3", "h4", "blockquote"):
            self.out.append("\n\n")
            if tag.startswith("h"):
                self.out.append("#" * int(tag[1]) + " ")
        elif tag == "br":
            self.out.append("\n")
        elif tag == "li":
            self.out.append("\n- ")
        elif tag in ("strong", "b"):
            self.out.append("**")
        elif tag in ("em", "i"):
            self.out.append("*")
        elif tag == "code" and not self.in_pre:
            self.out.append("`")
        elif tag == "pre":
            self.in_pre = True
            self.out.append("\n\n```\n")
        elif tag == "a":
            self.href = a.get("href")
            self.out.append("[")
        elif tag == "img":
            self.out.append(f"![{a.get('alt','')}]({a.get('src','')})")

    def handle_endtag(self, tag):
        if tag in ("strong", "b"):
            self.out.append("**")
        elif tag in ("em", "i"):
            self.out.append("*")
        elif tag == "code" and not self.in_pre:
            self.out.append("`")
        elif tag == "pre":
            self.in_pre = False
            self.out.append("\n```\n\n")
        elif tag == "a":
            self.out.append(f"]({self.href or ''})")
            self.href = None

    def handle_data(self, data):
        self.out.append(data)

    def text(self):
        s = "".join(self.out)
        s = re.sub(r"[ \t]+\n", "\n", s)
        return re.sub(r"\n{3,}", "\n\n", s).strip()


def html_to_md(fragment):
    p = HtmlToMarkdown()
    p.feed(fragment or "")
    return p.text()


def parse_time(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        for fmt in ("%b %d, %Y, %I:%M:%S %p %Z", "%B %d, %Y, %I:%M:%S %p %Z",
                    "%Y-%m-%d %H:%M:%S"):
            try:
                return datetime.strptime(value.strip(), fmt).replace(
                    tzinfo=timezone.utc)
            except ValueError:
                pass
    return None


def conversation_id(url):
    if not url:
        return None
    m = re.search(r"/app/(?:c/)?([A-Za-z0-9_-]{8,})", urlparse(url).path)
    return m.group(1) if m else None


def entries_from_json(path):
    data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    if isinstance(data, dict):
        data = data.get("conversations") or data.get("items") or []
    entries = []
    for item in data:
        if not isinstance(item, dict):
            continue
        title = item.get("title", "") or ""
        prompt = re.sub(r"^Prompted\s+", "", title).strip()
        response = ""
        for part in item.get("safeHtmlItem", []) or []:
            if isinstance(part, dict) and part.get("html"):
                response += html_to_md(part["html"]) + "\n\n"
        for d in item.get("details", []) or []:
            name = (d.get("name") or "").lower()
            if name in ("request", "prompt") and d.get("value"):
                prompt = d["value"].strip()
            if name in ("response", "answer") and d.get("value"):
                response = d["value"].strip()
        if prompt in ("Used Gemini Apps", "Gemini Apps"):
            prompt = ""
        if not prompt and not response.strip():
            continue
        entries.append({
            "prompt": prompt, "response": response.strip(),
            "time": parse_time(item.get("time") or item.get("timestamp")),
            "url": item.get("titleUrl") or item.get("url"),
        })
    return entries


class ActivityHtmlParser(HTMLParser):
    """Best-effort parse of Takeout MyActivity.html outer-cell blocks."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks, self.depth, self.current = [], 0, None

    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get("class", "")
        if self.current is None and "outer-cell" in cls:
            self.current, self.depth = [], 1
            return
        if self.current is not None:
            if tag == "div":
                self.depth += 1
            self.current.append(self.get_starttag_text() or "")

    def handle_endtag(self, tag):
        if self.current is None:
            return
        if tag == "div":
            self.depth -= 1
            if self.depth == 0:
                self.blocks.append("".join(self.current))
                self.current = None
                return
        self.current.append(f"</{tag}>")

    def handle_data(self, data):
        if self.current is not None:
            self.current.append(html_mod.escape(data))


def entries_from_html(path):
    parser = ActivityHtmlParser()
    parser.feed(path.read_text(encoding="utf-8", errors="replace"))
    entries = []
    for block in parser.blocks:
        text = html_to_md(block)
        m = re.search(r"Prompted\s+(.*?)(?:\n|$)", text, re.S)
        if not m:
            continue
        prompt = m.group(1).strip()
        rest = text[m.end():].strip()
        # Drop trailing timestamp / activity boilerplate lines.
        lines = [l for l in rest.splitlines()
                 if not re.match(r"^(Gemini Apps|Products:)", l.strip())]
        when = None
        for line in list(lines):
            when = parse_time(line.strip())
            if when:
                lines.remove(line)
                break
        url_m = re.search(r"\((https://gemini\.google\.com/[^)]+)\)", block)
        entries.append({"prompt": prompt, "response": "\n".join(lines).strip(),
                        "time": when, "url": url_m.group(1) if url_m else None})
    return entries


def slug_title(prompt):
    first = (prompt or "Gemini chat").splitlines()[0].strip() or "Gemini chat"
    return first[:60] + ("…" if len(first) > 60 else "")


def safe_filename(title):
    return re.sub(r'[\\/:*?"<>|]', "-", title).strip() or "Gemini chat"


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    src = Path(argv[1]).expanduser()
    out = Path(argv[2]).expanduser() if len(argv) > 2 else Path("gemini-takeout-markdown")
    files = []
    if src.is_dir():
        files = sorted(src.rglob("MyActivity.json")) or sorted(src.rglob("MyActivity*.html"))
        media_dir = files[0].parent if files else src
    elif src.is_file():
        files, media_dir = [src], src.parent
    if not files:
        print(f"No MyActivity.json/MyActivity.html found under {src}", file=sys.stderr)
        return 1

    entries = []
    for f in files:
        entries += entries_from_json(f) if f.suffix == ".json" else entries_from_html(f)
    if not entries:
        print("No Gemini turns found. Check you exported My Activity -> Gemini Apps.",
              file=sys.stderr)
        return 1
    entries.sort(key=lambda e: e["time"] or datetime.min.replace(tzinfo=timezone.utc))

    groups = defaultdict(list)
    for e in entries:
        cid = conversation_id(e["url"])
        day = e["time"].strftime("%Y-%m-%d") if e["time"] else "undated"
        groups[cid or f"day:{day}"].append(e)

    out.mkdir(parents=True, exist_ok=True)
    # Copy sibling media so generated/uploaded files survive beside the text.
    copied = {}
    for p in media_dir.iterdir() if media_dir.is_dir() else []:
        if p.is_file() and p.suffix.lower() in MEDIA_EXTS:
            dest_dir = out / "_attachments"
            dest_dir.mkdir(exist_ok=True)
            shutil.copy2(p, dest_dir / p.name)
            copied[p.name] = f"_attachments/{p.name}"

    written = 0
    for key, turns in groups.items():
        first, last = turns[0], turns[-1]
        title = slug_title(first["prompt"]) if not key.startswith("day:") \
            else f"Gemini chats {key[4:]}"
        date = first["time"].strftime("%Y-%m-%d") if first["time"] else "undated"
        cid = key if not key.startswith("day:") else "takeout-" + key[4:]
        lines = ["---", "platform: gemini", f"conversation_id: {cid}",
                 f"title: {json.dumps(title, ensure_ascii=False)}"]
        if first["url"]:
            lines.append(f"url: {first['url']}")
        for label, e in (("created_at", first), ("updated_at", last)):
            if e["time"]:
                lines.append(f"{label}: {e['time'].astimezone(timezone.utc):%Y-%m-%dT%H:%M:%SZ}")
        lines += ["source: google-takeout", "---", "", f"# {title}", ""]
        for e in turns:
            stamp = e["time"].astimezone().strftime("%Y-%m-%d %H:%M:%S") if e["time"] else "unknown time"
            response = e["response"] or "*(no response recorded)*"
            for name, rel in copied.items():
                response = response.replace(name, rel)
            lines += [f"## Turn · {stamp}", "", "**User**", "",
                      e["prompt"] or "*(no prompt text)*", "",
                      "**Assistant**", "", response, ""]
        fname = f"{date} {safe_filename(title)} ({cid}).md"
        (out / fname).write_text("\n".join(lines), encoding="utf-8")
        written += 1
    print(f"Wrote {written} Markdown files ({len(entries)} turns, "
          f"{len(copied)} media files) to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
