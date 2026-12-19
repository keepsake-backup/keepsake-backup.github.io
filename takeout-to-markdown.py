#!/usr/bin/env python3
"""Convert a Google Takeout Gemini Apps activity export to Markdown.

Free companion to Keepsake. Standard library only; runs locally, uploads
nothing.

Usage:
  python3 takeout-to-markdown.py <export> [output-folder]
      [--account-email you@example.com] [--dry-run] [--force]

<export> may be a Takeout .zip, an unzipped Takeout folder, or a single
MyActivity.json / MyActivity.html file. In Takeout, chats live under
My Activity -> Gemini Apps (the separate "Gemini" entry is Gems/Scheduled
Actions, not chats). JSON is recommended; HTML (English) also works.

Output: one Markdown file per conversation when the export carries a
conversation URL, otherwise one file per day (undated turns without a
URL get their own file), written under
<output>/gemini/<account>/, where <account> is --account-email
(sanitized exactly as the extension sanitizes it) when given —
that is the folder Keepsake itself syncs into, e.g.
gemini/you@example.com/ — and account-0 when the flag is omitted.
Point Keepsake at <output> as its archive (base) folder. Files end with a
"## Your notes" section; re-running preserves anything you wrote
under that heading, and removes older generated copies of the same
conversation (including pre-layout copies in <output> itself) so a
rerun never leaves duplicates. Existing files that this script did
not generate are never overwritten unless --force is given. Only
media files actually referenced by a chat are copied to
gemini/<account>/_attachments/; symlinks are never followed. An
export containing both MyActivity.json and MyActivity.html is read
from both, with duplicate turns merged (JSON wins). Two different
activity files under one zip member name are both read and merged;
a duplicated attachment name with different content is skipped with
a warning rather than silently keeping one copy.
"""
import argparse
import hashlib
import html as html_mod
import json
import os
import re
import sys
import tempfile
import unicodedata
import zipfile
import zlib
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

__version__ = "1.3.3"

MEDIA_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tif",
              ".tiff", ".heic", ".heif", ".avif", ".mp4", ".mov", ".webm",
              ".mkv", ".avi", ".mp3", ".wav", ".m4a", ".ogg", ".opus",
              ".flac", ".aac", ".pdf", ".txt", ".md", ".csv", ".tsv",
              ".json", ".rtf", ".doc", ".docx", ".xls", ".xlsx", ".ppt",
              ".pptx", ".odt", ".ods", ".odp", ".zip"}
MAX_TEXT_BYTES = 1 << 30          # a MyActivity file larger than this is not one
MAX_MEDIA_BYTES = 2 << 30
NOTES_HEADING = "## Your notes"
NOTES_MARKER = "<!-- keepsake:notes -->"
ARCHIVE_SUBDIR = Path("gemini") / "account-0"
RESERVED_SEGMENTS = {"_attachments", "projects"}


def account_segment(email):
    """Folder segment for --account-email, sanitized exactly as the
    extension sanitizes the account email it syncs into
    (framework/folder-pattern.ts accountSegmentForEmail), so
    converted history lands in the same folder as live sync.
    Returns None for an address that cannot be a folder segment;
    the caller rejects it instead of guessing."""
    if not email:
        return None
    lowered = email.strip().lower()
    cleaned = re.sub(r'[<>:"|?*\\/\x00-\x1f\x7f]', "-",
                     lowered).rstrip(". ")
    if (not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", cleaned)
            or cleaned in (".", "..") or cleaned in RESERVED_SEGMENTS
            or cleaned in WINDOWS_RESERVED):
        return None
    # Plain lowercase-ASCII needing no sanitizing is verbatim;
    # anything else (sanitized, long, non-ASCII, or already
    # ending in ~<16 hex>) carries a 64-bit SHA-256 suffix of
    # the full address, matching the extension, so distinct
    # accounts never merge into one folder.
    if (cleaned == lowered and len(cleaned) <= 80
            and re.fullmatch(r"[!-~]+", cleaned)
            and not re.search(r"~[0-9a-f]{16}$", cleaned)):
        return cleaned
    digest = hashlib.sha256(
        lowered.encode("utf-8", "replace")).hexdigest()[:16]
    prefix = re.sub(r"[\ud800-\udfff]", "", cleaned)
    prefix = prefix.encode("utf-8")[:63].decode(
        "utf-8", "ignore").rstrip(". ")
    return f"{prefix}~{digest}"
WINDOWS_RESERVED = {"con", "prn", "aux", "nul"} | {
    f"{p}{n}" for p in ("com", "lpt") for n in range(1, 10)}
# Abbreviations in Takeout HTML timestamps. The abbreviation itself encodes
# standard vs daylight time, so a fixed offset is right for each.
TZ_ABBREVS = {
    "UTC": 0, "GMT": 0, "EST": -5, "EDT": -4, "CST": -6, "CDT": -5,
    "MST": -7, "MDT": -6, "PST": -8, "PDT": -7, "AKST": -9, "AKDT": -8,
    "HST": -10, "BST": 1, "CET": 1, "CEST": 2, "EET": 2, "EEST": 3,
    "IST": 5.5, "JST": 9, "AEST": 10, "AEDT": 11, "ACST": 9.5,
    "ACDT": 10.5, "AWST": 8, "NZST": 12, "NZDT": 13,
}
_EXT_ALT = "|".join(sorted((e[1:] for e in MEDIA_EXTS), key=len, reverse=True))
MEDIA_NAME_RE = re.compile(
    r"[^\s<>\"'()\[\]{}|]+\.(?:" + _EXT_ALT + r")", re.I)
MEDIA_EXT_RE = re.compile(r"\.(?:" + _EXT_ALT + r")(?![A-Za-z0-9])", re.I)
# Corrupt archives surface as any of these, depending on where they break.
ARCHIVE_ERRORS = (OSError, EOFError, RuntimeError, NotImplementedError,
                  zipfile.BadZipFile, zlib.error)


def clean_text(value):
    """Coerce to str, dropping NULs and bidi/zero-width spoofing controls."""
    if not isinstance(value, str):
        return ""
    # Lone surrogates (legal in JSON, e.g. "\ud800") would crash every
    # later UTF-8 encode; replace them instead of dying on one bad turn.
    return "".join("\ufffd" if 0xD800 <= ord(c) <= 0xDFFF else c
                   for c in value
                   if c not in "\x00\u200b\u200e\u200f\u202a\u202b\u202c"
                              "\u202d\u202e\u2066\u2067\u2068\u2069\ufeff")


def safe_link(url, image=False):
    """Return a Markdown-safe link destination, or None to drop the link.

    Only http(s)/mailto and plain relative paths survive; javascript:,
    data:, file:, protocol-relative and control-character URLs do not.
    """
    url = clean_text(url).strip()
    if not url or any(ord(c) < 0x20 for c in url):
        return None
    parsed = urlparse(url)
    if parsed.scheme:
        allowed = ("http", "https") if image else ("http", "https", "mailto")
        if parsed.scheme.lower() not in allowed:
            return None
        return quote(url, safe=":/?#[]@!$&'*+,;=~%._-")
    if url.startswith(("//", "\\")) or ":" in url.split("/")[0]:
        return None
    return quote(unquote(url), safe="/~%._-")


def escape_alt(text):
    return clean_text(text).replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")


class HtmlToMarkdown(HTMLParser):
    # embed/iframe/object/video/audio are NOT skipped: they carry the
    # attachment reference, and <embed> is a void element — counting it
    # as a skip-open would swallow the rest of the document waiting for
    # an end tag that never comes.
    SKIP_TAGS = {"script", "style", "form", "button", "select",
                 "textarea", "noscript", "svg", "head"}
    MEDIA_TAGS = {"embed": "src", "iframe": "src", "object": "data",
                  "video": "src", "audio": "src", "source": "src"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.links, self.skip = [], [], 0
        self.pre_buf, self.pre_depth = None, 0
        self.ol_counters = []

    def _media_link(self, tag, attrs):
        dest = safe_link(attrs.get(self.MEDIA_TAGS[tag]) or "")
        if dest:
            label = escape_alt(attrs.get("title") or attrs.get("alt") or
                               Path(unquote(urlparse(dest).path)).name or
                               "embedded file")
            self.out.append(f" [{label}]({dest}) ")

    def handle_starttag(self, tag, attrs):
        if self.pre_buf is not None:
            if tag == "pre":
                self.pre_depth += 1
            elif tag == "br":
                self.pre_buf.append("\n")
            return
        if tag in self.SKIP_TAGS:
            self.skip += 1
            return
        if self.skip:
            return
        a = dict(attrs)
        if tag in self.MEDIA_TAGS:
            self._media_link(tag, a)
        elif tag in ("p", "div", "section", "article", "table", "tr"):
            self.out.append("\n\n")
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.out.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "blockquote":
            self.out.append("\n\n> ")
        elif tag == "hr":
            self.out.append("\n\n---\n\n")
        elif tag == "br":
            self.out.append("\n")
        elif tag == "ol":
            self.ol_counters.append(0)
        elif tag == "ul":
            self.ol_counters.append(None)
        elif tag == "li":
            if self.ol_counters and self.ol_counters[-1] is not None:
                self.ol_counters[-1] += 1
                self.out.append(f"\n{self.ol_counters[-1]}. ")
            else:
                self.out.append("\n- ")
        elif tag in ("td", "th"):
            self.out.append(" | ")
        elif tag in ("strong", "b"):
            self.out.append("**")
        elif tag in ("em", "i"):
            self.out.append("*")
        elif tag == "code":
            self.out.append("`")
        elif tag == "pre":
            self.pre_buf, self.pre_depth = [], 1
        elif tag == "a":
            dest = safe_link(a.get("href") or "")
            self.links.append((dest, len(self.out)))
            if dest:
                self.out.append("[")
        elif tag == "img":
            src = a.get("src") or a.get("data-src") or ""
            if not src and a.get("srcset"):
                src = a["srcset"].split(",")[0].strip().split(" ")[0]
            dest = safe_link(src, image=True)
            if dest:
                self.out.append(f"![{escape_alt(a.get('alt') or '')}]({dest})")

    def handle_endtag(self, tag):
        if self.pre_buf is not None:
            if tag == "pre":
                self.pre_depth -= 1
                if self.pre_depth == 0:
                    content = "".join(self.pre_buf).strip("\n")
                    self.pre_buf = None
                    # Fence longer than any backtick run inside, so code
                    # containing ``` cannot break out of the block.
                    longest = max((len(m) for m in re.findall(r"`+", content)),
                                  default=0)
                    fence = "`" * max(3, longest + 1)
                    self.out.append(f"\n\n{fence}\n{content}\n{fence}\n\n")
            return
        if tag in self.SKIP_TAGS:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        if tag in ("strong", "b"):
            self.out.append("**")
        elif tag in ("em", "i"):
            self.out.append("*")
        elif tag == "code":
            self.out.append("`")
        elif tag in ("ol", "ul"):
            if self.ol_counters:
                self.ol_counters.pop()
            self.out.append("\n")
        elif tag == "a":
            dest, start = self.links.pop() if self.links else (None, 0)
            if dest:
                if not "".join(self.out[start + 1:]).strip():
                    self.out.append(dest)  # empty link text: keep the URL
                self.out.append(f"]({dest})")

    def handle_data(self, data):
        if self.pre_buf is not None:
            self.pre_buf.append(data)
        elif not self.skip:
            self.out.append(data)

    def text(self):
        if self.pre_buf is not None:  # unclosed <pre>: flush, don't lose it
            self.handle_endtag("pre")
        s = "".join(self.out)
        s = re.sub(r"[ \t]+\n", "\n", s)
        return re.sub(r"\n{3,}", "\n\n", s).strip()


def html_to_md(fragment):
    parser = HtmlToMarkdown()
    try:
        parser.feed(fragment or "")
        parser.close()
    except Exception:
        return clean_text(re.sub(r"<[^>]+>", " ", fragment or "")).strip()
    return parser.text()


def _sane_time(parsed):
    """Reject absurd years: astimezone() on year 1/9999 overflows, and a
    Gemini turn cannot predate the product by decades."""
    if parsed is None or not 1995 <= parsed.year <= 2100:
        return None
    return parsed


def parse_time(value):
    """Parse a Takeout timestamp to an aware datetime (UTC if unstated)."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)) or (
            isinstance(value, str) and re.fullmatch(r"\d{10,16}", value.strip())):
        epoch = float(value)
        while epoch > 4102444800:  # past 2100 in seconds: ms/us/ns input
            epoch /= 1000
        try:
            return _sane_time(datetime.fromtimestamp(epoch, timezone.utc))
        except (OverflowError, OSError, ValueError):
            return None
    if not isinstance(value, str) or not value.strip():
        return None
    value = value.strip()
    iso = re.sub(r"([+-]\d{2})(\d{2})$", r"\1:\2",
                 value.replace("Z", "+00:00").replace("z", "+00:00"))
    iso = re.sub(r"([+-]\d{2})$", r"\1:00", iso)
    try:
        parsed = datetime.fromisoformat(iso)
        return _sane_time(parsed if parsed.tzinfo
                          else parsed.replace(tzinfo=timezone.utc))
    except ValueError:
        pass
    m = re.match(r"^(.*?)\s+(GMT|UTC)([+-]\d{1,2})(?::(\d{2}))?$", value)
    if m:
        # The sign applies to the whole offset: GMT-0:30 is behind
        # UTC even though its hour part parses as 0.
        sign = -1 if m.group(3).startswith("-") else 1
        offset = timezone(sign * timedelta(hours=abs(int(m.group(3))),
                                           minutes=int(m.group(4) or 0)))
        value, fixed_offset = m.group(1), offset
    else:
        fixed_offset = None
        m = re.match(r"^(.*?)\s+([A-Z]{2,5})$", value)
        if m and m.group(2) in TZ_ABBREVS:
            fixed_offset = timezone(timedelta(hours=TZ_ABBREVS[m.group(2)]))
            value = m.group(1)
    for fmt in ("%b %d, %Y, %I:%M:%S %p", "%B %d, %Y, %I:%M:%S %p",
                "%b %d, %Y, %I:%M %p", "%B %d, %Y, %I:%M %p",
                "%b %d, %Y, %H:%M:%S", "%b %d, %Y, %H:%M",
                "%d %b %Y, %H:%M:%S", "%d %B %Y, %H:%M:%S",
                "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return _sane_time(datetime.strptime(value, fmt).replace(
                tzinfo=fixed_offset or timezone.utc))
        except ValueError:
            pass
    return None


def valid_gemini_url(url):
    """Only a clean https://gemini.google.com URL may reach frontmatter."""
    url = clean_text(url).strip()
    if not url or any(ord(c) <= 0x20 for c in url):
        return None
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != "gemini.google.com":
        return None
    return url


def conversation_id(url):
    if not valid_gemini_url(url):
        return None
    m = re.search(r"/app/(?:c/)?([A-Za-z0-9_-]{8,})$", urlparse(url).path)
    return m.group(1) if m else None


def _exact_media_ref(value):
    """A structured filename/path/URL value, spaces and all, or None."""
    if not isinstance(value, str):
        return None
    value = clean_text(value).strip()
    if not value:
        return None
    if "://" in value:
        value = unquote(urlparse(value).path)
    else:
        value = unquote(value)
    parts = [part for part in value.replace("\\", "/").split("/")
             if part not in ("", ".")]
    if not parts or ".." in parts:
        return None
    if Path(parts[-1]).suffix.lower() not in MEDIA_EXTS:
        return None
    return parts[-1]


def media_refs_from_text(*texts):
    """Media names referenced in prose/markdown (best effort).

    Bare tokens cannot contain spaces, so "my photo.png" in prose is
    only resolved later against the files actually beside the export
    (see Source.match_media_in_text); markdown destinations and quoted
    names are captured exactly here.
    """
    refs = set()
    for text in texts:
        text = text or ""
        for dest in re.findall(r"\]\(\s*<?([^)>\s]+)>?(?:\s+\"[^\"]*\")?\s*\)", text):
            ref = _exact_media_ref(dest)
            if ref:
                refs.add(ref)
        for quoted in re.findall(r"[\"\']([^\"\'\n]{1,255})[\"\']", text):
            ref = _exact_media_ref(quoted)
            if ref:
                refs.add(ref)
        for match in MEDIA_NAME_RE.findall(text):
            ref = _exact_media_ref(match)
            if ref:
                refs.add(Path(ref).name)
    return refs


def media_refs_from_value(value):
    """Collect local media filenames from subtitles/attachedFiles shapes.

    Iterative: a deeply nested export value must not RecursionError.
    """
    refs, stack = set(), [value]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            refs |= media_refs_from_text(item)
            ref = _exact_media_ref(item)
            if ref:
                refs.add(ref)
        elif isinstance(item, dict):
            for key in ("name", "url", "file", "filename", "path"):
                if key in item:
                    stack.append(item[key])
        elif isinstance(item, list):
            stack.extend(item)
    return refs


def _is_gemini_label(label):
    label = re.sub(r"[^a-z0-9]+", " ", clean_text(label).lower()).strip()
    return "gemini" in label or label == "bard" or label.startswith("bard ")


def _skip_for_header(header, labels):
    """True for non-chat activity: other products, and the separate
    "Gemini" (Gems/Scheduled Actions) entry, which is not chats even
    though its URLs point at gemini.google.com. A "Gemini Apps" label
    anywhere wins over a bare "Gemini" header."""
    norm = re.sub(r"[^a-z0-9]+", " ", clean_text(header).lower()).strip()
    if norm == "gemini" and not any(
            "gemini app" in re.sub(r"[^a-z0-9]+", " ", l.lower())
            for l in labels):
        return True
    present = [l for l in labels if clean_text(l).strip()]
    return bool(present) and not any(_is_gemini_label(l) for l in present)


def entries_from_json_text(text):
    """Return (entries, skipped_non_gemini). Raises ValueError on bad JSON."""
    data = json.loads(text)
    if isinstance(data, dict):
        data = data.get("conversations") or data.get("items") or []
    if not isinstance(data, list):
        raise ValueError("top level is not a list of activity entries")
    entries, skipped = [], 0
    for item in data:
        if not isinstance(item, dict):
            continue
        header = clean_text(item.get("header")).strip()
        products = item.get("products") if isinstance(item.get("products"), list) else []
        labels = [header] + [clean_text(p) for p in products]
        title_hint = clean_text(item.get("title"))
        if _skip_for_header(header, labels) or (
                not any(l.strip() for l in labels)
                and not title_hint.startswith("Prompted")
                and "gemini" not in title_hint.lower()
                and not valid_gemini_url(item.get("titleUrl") or item.get("url"))):
            skipped += 1
            continue
        title = clean_text(item.get("title"))
        prompt = re.sub(r"^Prompted\s+", "", title).strip()
        response = ""
        safe_html = item.get("safeHtmlItem") or []
        if isinstance(safe_html, (str, dict)):
            safe_html = [safe_html]
        if isinstance(safe_html, list):
            for part in safe_html:
                fragment = part if isinstance(part, str) else (
                    part.get("html") if isinstance(part, dict) else None)
                if fragment:
                    response += html_to_md(clean_text(fragment)) + "\n\n"
        details = item.get("details") or []
        if isinstance(details, dict):
            details = [{"name": k, "value": v} for k, v in details.items()]
        plain_response = ""
        if isinstance(details, list):
            for detail in details:
                if not isinstance(detail, dict):
                    continue
                name = clean_text(detail.get("name")).lower()
                value = clean_text(detail.get("value")).strip()
                if name in ("request", "prompt") and value:
                    prompt = value
                elif name in ("response", "answer") and value:
                    plain_response = value
        if not response.strip():
            response = plain_response
        if prompt in ("Used Gemini Apps", "Gemini Apps"):
            prompt = ""
        if not prompt and not response.strip():
            continue
        media = media_refs_from_text(prompt, response)
        media |= media_refs_from_value(item.get("subtitles"))
        media |= media_refs_from_value(item.get("attachedFiles"))
        entries.append({
            "prompt": prompt, "response": response.strip(),
            "time": parse_time(item.get("time") or item.get("timestamp")),
            "url": valid_gemini_url(item.get("titleUrl") or item.get("url")),
            "media": media,
        })
    return entries, skipped


class ActivityHtmlParser(HTMLParser):
    """Best-effort parse of Takeout MyActivity.html outer-cell blocks."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks, self.depth, self.current = [], 0, None

    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get("class", "") or ""
        if self.current is None and "outer-cell" in cls.split():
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


def entries_from_html_text(text):
    parser = ActivityHtmlParser()
    parser.feed(text)
    parser.close()
    entries, skipped = [], 0
    for block in parser.blocks:
        rendered = html_to_md(block)
        m = re.search(r"Prompted\s+(.*?)(?:\n\n|\Z)", rendered, re.S)
        if not m:
            skipped += 1
            continue
        # The product header precedes "Prompted" in a Takeout block;
        # other products (and bare "Gemini" Gems blocks) are not chats.
        head_lines = [l.strip() for l in rendered[:m.start()].splitlines()
                      if l.strip()]
        if head_lines and len(head_lines[-1]) < 80 and _skip_for_header(
                head_lines[-1], head_lines):
            skipped += 1
            continue
        prompt = m.group(1).strip()
        lines = rendered[m.end():].strip().splitlines()
        # Timestamp/boilerplate only ever trails the block; a date inside
        # the answer itself must survive.
        when = None
        for _ in range(4):
            if not lines:
                break
            tail = lines[-1].strip()
            parsed = parse_time(tail)
            if parsed and when is None:
                when = parsed
                lines.pop()
            elif re.match(r"^(Gemini Apps|Products:.*|Why is this here\?)$", tail):
                lines.pop()
            else:
                break
        url = None
        for href in re.findall(r'href="([^"]+)"', block):
            url = valid_gemini_url(html_mod.unescape(href))
            if url:
                break
        response = "\n".join(lines).strip()
        media = media_refs_from_text(prompt, response)
        for ref in re.findall(r'(?:src|href)="([^"]+)"', block):
            media |= media_refs_from_value(html_mod.unescape(ref))
        entries.append({"prompt": prompt, "response": response, "time": when,
                        "url": url, "media": media})
    return entries, skipped


def slug_title(prompt):
    first = (prompt or "Gemini chat").splitlines()[0].strip() or "Gemini chat"
    return first[:60] + ("…" if len(first) > 60 else "")


def safe_filename(title, date, cid):
    """A filename safe on macOS/Linux/Windows and within byte limits."""
    name = unicodedata.normalize("NFC", clean_text(title))
    name = re.sub(r'[\\/:*?"<>|\x00-\x1f\x7f]', lambda m: "-" if m.group() in "\\/:" else "", name)
    name = re.sub(r"\s+", " ", name).strip(" .") or "Gemini chat"
    if name.split(".")[0].lower() in WINDOWS_RESERVED:
        name = "_" + name
    # A pathological conversation id must not blow the filename budget
    # (or the filesystem limit); frontmatter keeps the full id.
    short_cid = cid if len(cid) <= 48 else (
        cid[:32] + "-" + hashlib.sha256(cid.encode()).hexdigest()[:12])
    suffix = f" ({short_cid}).md"
    budget = 180 - len(f"{date} ".encode()) - len(suffix.encode())
    while len(name.encode()) > budget and name:
        name = name[:-1].rstrip(" .")
    return f"{date} {name or 'Gemini chat'}{suffix}"


def read_capped(stream, limit=MAX_TEXT_BYTES):
    data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"activity file exceeds {limit // (1 << 20)} MiB")
    return data.decode("utf-8", errors="replace")


class Source:
    """One activity file plus where its referenced media may live."""
    def __init__(self, label, entries, media_dir=None, zip_path=None,
                 zip_prefix="", warnings=None):
        self.label, self.entries = label, entries
        self.media_dir, self.zip_path, self.zip_prefix = media_dir, zip_path, zip_prefix
        self.warnings = warnings
        self._available = None  # basename -> [relative paths]
        self._ambiguous = set()  # rel paths duplicated with distinct bytes

    def available_media(self):
        """Map basename -> relative paths of media beside the activity
        file (including subfolders). Symlinks are never listed."""
        if self._available is not None:
            return self._available
        found = defaultdict(list)
        if self.zip_path is not None:
            # Two different files under one member name: opening by
            # name reads only the last, silently substituting one
            # attachment for another. Identical copies (same size
            # and CRC) are harmless; distinct ones are ambiguous
            # and skipped with a warning instead of guessing.
            fingerprints = {}
            try:
                with zipfile.ZipFile(self.zip_path) as archive:
                    for info in archive.infolist():
                        name = info.filename
                        if info.is_dir() or not name.startswith(self.zip_prefix):
                            continue
                        rel = name[len(self.zip_prefix):]
                        if (rel and ".." not in Path(rel).parts
                                and Path(rel).suffix.lower() in MEDIA_EXTS):
                            fingerprint = (info.file_size, info.CRC)
                            if rel in fingerprints:
                                if fingerprints[rel] != fingerprint:
                                    self._ambiguous.add(rel)
                                continue
                            fingerprints[rel] = fingerprint
                            found[Path(rel).name].append(rel)
            except ARCHIVE_ERRORS:
                pass
            if self._ambiguous and self.warnings is not None:
                for rel in sorted(self._ambiguous):
                    warning = (
                        f"{self.zip_path}!{self.zip_prefix}{rel}: duplicate "
                        "files with different content under one name; "
                        "attachment skipped — re-download the export")
                    if warning not in self.warnings:
                        self.warnings.append(warning)
        elif self.media_dir is not None:
            for root, dirs, files in os.walk(self.media_dir, followlinks=False):
                dirs[:] = [d for d in dirs
                           if not (Path(root) / d).is_symlink()]
                for filename in files:
                    path = Path(root) / filename
                    if (Path(filename).suffix.lower() in MEDIA_EXTS
                            and not path.is_symlink()):
                        found[filename].append(
                            str(path.relative_to(self.media_dir)))
        self._available = dict(found)
        return self._available

    def match_media_in_text(self, *texts):
        """Resolve media names mentioned in prose against real files.

        This is what makes names with spaces/parentheses work: a bare
        token regex can only see "photo.png" inside "my photo.png",
        but the export folder knows the true name. Candidates ending
        at each media extension are checked against the real listing.
        """
        available = self.available_media()
        if not available:
            return set()
        refs = set()
        for text in texts:
            for variant in {text or "", unquote(text or "")}:
                for match in MEDIA_EXT_RE.finditer(variant):
                    end = match.end()
                    window_start = max(0, end - 255)
                    starts = {window_start}
                    for i in range(window_start, match.start()):
                        if variant[i] in " \t\n([\"{\'\\/:;,*_`>=":
                            starts.add(i + 1)
                    for start in starts:
                        candidate = variant[start:end].strip()
                        if candidate in available:
                            refs.update(available[candidate])
        return refs

    def resolve_refs(self, refs, *texts):
        """Turn extracted refs into relative paths beside the export,
        dropping suffix duplicates ("final.docx" beside the exact
        "report final.docx") and adding prose matches."""
        available = self.available_media()
        resolved = set()
        for ref in refs:
            name = Path(ref).name
            if name in available:
                resolved.update(available[name])
            else:
                resolved.add(name)
        resolved |= self.match_media_in_text(*texts)
        # A bare suffix of a longer resolved name is the same file seen
        # through the token regex, not a second missing attachment.
        return {ref for ref in resolved
                if not any(other != ref and other.endswith(" " + Path(ref).name)
                           for other in resolved)}

    def open_media(self, ref):
        """Return a binary stream for a referenced media file, or None.

        Never follows symlinks and never leaves the export folder/member
        directory, whatever the chat text claims the filename is.
        """
        name = Path(ref).name
        if Path(name).suffix.lower() not in MEDIA_EXTS:
            return None
        rels = self.available_media().get(name, [])
        rel = ref if ref in rels else (rels[0] if len(rels) == 1 else None)
        if rel is None:
            # Not in the listing (missing, symlinked, or ambiguous
            # basename): only a plain basename beside the activity
            # file may still be tried, and the checks below apply.
            if Path(ref).name != ref:
                return None
            rel = ref
        if rel in self._ambiguous:
            return None
        if self.zip_path is not None:
            member = self.zip_prefix + rel
            try:
                with zipfile.ZipFile(self.zip_path) as archive:
                    info = archive.getinfo(member)
                    if (info.is_dir() or info.file_size > MAX_MEDIA_BYTES
                            or info.flag_bits & 0x1):  # encrypted
                        return None
                return _ZipMemberStream(self.zip_path, member)
            except ARCHIVE_ERRORS:
                return None
        if self.media_dir is None:
            return None
        candidate = self.media_dir / rel
        try:
            if candidate.is_symlink() or not candidate.is_file():
                return None
            base = self.media_dir.resolve()
            if base not in candidate.resolve().parents:
                return None
            if candidate.stat().st_size > MAX_MEDIA_BYTES:
                return None
            return candidate.open("rb")
        except OSError:
            return None


class _ZipMemberStream:
    def __init__(self, zip_path, member):
        self.archive = zipfile.ZipFile(zip_path)
        self.stream = self.archive.open(member)

    def read(self, size=-1):
        return self.stream.read(size)

    def close(self):
        try:
            self.stream.close()
        except ARCHIVE_ERRORS:
            pass
        self.archive.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def discover(src, warnings):
    """Find activity files under src; return (sources, skipped_non_gemini)."""
    sources, skipped = [], 0

    def add(label, text, is_json, **media_kw):
        nonlocal skipped
        try:
            entries, skip = (entries_from_json_text(text) if is_json
                             else entries_from_html_text(text))
        except (ValueError, RecursionError) as exc:
            warnings.append(f"{label}: could not parse ({exc})")
            return
        skipped += skip
        sources.append(Source(label, entries, warnings=warnings, **media_kw))

    if src.is_file() and src.suffix.lower() == ".zip":
        try:
            archive = zipfile.ZipFile(src)
        except ARCHIVE_ERRORS:
            warnings.append(f"{src}: not a readable zip file")
            return sources, skipped
        with archive:
            try:
                infos = [info for info in archive.infolist()
                         if not info.is_dir()
                         and Path(info.filename).name.lower()
                         in ("myactivity.json", "myactivity.html",
                             "myactivity.htm")]
            except ARCHIVE_ERRORS as exc:
                warnings.append(f"{src}: could not list zip contents ({exc})")
                return sources, skipped
            # Both formats: a mixed export (JSON for one account/folder,
            # HTML for another) must not silently drop the HTML half.
            # JSON first so duplicate turns keep the JSON rendering.
            # Open by ZipInfo, not name: two different activity files
            # under one member name must both merge — opening by name
            # reads only the last and silently drops the first half.
            seen_names = {}
            for info in sorted(infos, key=lambda i: (
                    not i.filename.lower().endswith(".json"),
                    i.filename, i.header_offset)):
                name = info.filename
                seen_names[name] = seen_names.get(name, 0) + 1
                label = f"{src}!{name}"
                if seen_names[name] > 1:
                    label += f" (copy {seen_names[name]})"
                prefix = name[:len(name) - len(Path(name).name)]
                try:
                    with archive.open(info) as stream:
                        text = read_capped(stream)
                except (ValueError,) + ARCHIVE_ERRORS as exc:
                    warnings.append(f"{label}: could not read ({exc})")
                    continue
                add(label, text, name.lower().endswith(".json"),
                    zip_path=src, zip_prefix=prefix)
        return sources, skipped

    if src.is_dir():
        found = []
        for root, dirs, files in os.walk(src, followlinks=False):
            dirs[:] = [d for d in dirs if not (Path(root) / d).is_symlink()]
            for filename in files:
                if filename.lower() in ("myactivity.json", "myactivity.html",
                                        "myactivity.htm"):
                    found.append(Path(root) / filename)
        for path in sorted(found,
                           key=lambda f: (f.suffix.lower() != ".json", str(f))):
            if path.is_symlink():
                warnings.append(f"{path}: skipped symlinked activity file")
                continue
            try:
                with path.open("rb") as stream:
                    text = read_capped(stream)
            except (OSError, ValueError) as exc:
                warnings.append(f"{path}: could not read ({exc})")
                continue
            add(str(path), text, path.suffix.lower() == ".json",
                media_dir=path.parent)
        return sources, skipped

    if src.is_file():
        suffix = src.suffix.lower()
        if suffix not in (".json", ".html", ".htm"):
            warnings.append(f"{src}: expected a Takeout .zip, folder, "
                            "MyActivity.json, or MyActivity.html")
            return sources, skipped
        if src.is_symlink():
            warnings.append(f"{src}: refusing to follow a symlinked activity file")
            return sources, skipped
        try:
            with src.open("rb") as stream:
                text = read_capped(stream)
        except (OSError, ValueError) as exc:
            warnings.append(f"{src}: could not read ({exc})")
            return sources, skipped
        add(str(src), text, suffix == ".json", media_dir=src.parent)
        return sources, skipped

    warnings.append(f"{src}: no such file or folder")
    return sources, skipped


def atomic_write(path, data_bytes):
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".keepsake-tmp-")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data_bytes)
        try:
            os.chmod(tmp, 0o600)
        except OSError:
            pass
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _hash_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_attachment_name(name):
    safe = re.sub(r'[\\/:*?"<>|\x00-\x1f\x7f]', "-", clean_text(name))
    safe = re.sub(r"\s+", " ", safe).strip(" .") or "attachment"
    stem, ext = Path(safe).stem, Path(safe).suffix
    if stem.lower() in WINDOWS_RESERVED:
        stem = "_" + stem
    while len((stem + ext).encode()) > 180 and stem:
        stem = stem[:-1].rstrip(" .")
    return (stem or "attachment") + ext


def copy_media(source, name, attachments_dir, force, dry_run, planned=None,
               fallback_path=None):
    """Copy one referenced media file; return its _attachments/ rel path.

    Never overwrites different content — not even with --force, which
    would corrupt another conversation already linking that name.
    Collisions (same basename, different bytes) get a hash suffix,
    then a counter, so a copy only fails when the source is unreadable.
    `planned` tracks dry-run destinations so two different files that
    would land on one name are still told apart.
    """
    stream = source.open_media(name)
    if stream is None and fallback_path is not None:
        try:
            if not fallback_path.is_symlink() and fallback_path.is_file():
                stream = fallback_path.open("rb")
        except OSError:
            stream = None
    if stream is None:
        # Already copied by an earlier run and the export is gone:
        # keep the link pointing at the file that is still there.
        existing = attachments_dir / safe_attachment_name(Path(name).name)
        if existing.is_file() and not existing.is_symlink():
            return f"_attachments/{existing.name}"
        return None
    if attachments_dir.is_symlink():
        stream.close()
        return None
    digest = hashlib.sha256()
    tmp_path = None
    try:
        handle = None
        if not dry_run:
            attachments_dir.mkdir(parents=True, exist_ok=True)
            fd, tmp_path = tempfile.mkstemp(dir=attachments_dir,
                                            prefix=".keepsake-tmp-")
            handle = os.fdopen(fd, "wb")
        total = 0
        with stream:
            while True:
                chunk = stream.read(1 << 20)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_MEDIA_BYTES:
                    if handle:
                        handle.close()
                    return None
                digest.update(chunk)
                if handle:
                    handle.write(chunk)
        if handle:
            handle.close()
            try:
                os.chmod(tmp_path, 0o600)
            except OSError:
                pass
        safe_name = safe_attachment_name(Path(name).name)
        stem, ext = Path(safe_name).stem, Path(safe_name).suffix
        full = digest.hexdigest()
        candidates = [safe_name, f"{stem}-{full[:8]}{ext}",
                      f"{stem}-{full}{ext}"] + [
            f"{stem}-{full[:8]}-{n}{ext}" for n in range(2, 100)]
        for candidate in candidates:
            dest = attachments_dir / candidate
            if dest.is_symlink() or dest.is_dir():
                continue
            if planned is not None and candidate in planned:
                if planned[candidate] == full:
                    return f"_attachments/{candidate}"
                continue
            if dest.exists():
                try:
                    if _hash_file(dest) == full:
                        if planned is not None:
                            planned[candidate] = full
                        return f"_attachments/{candidate}"
                except OSError:
                    continue
                continue  # different content: never overwrite
            if planned is not None:
                planned[candidate] = full
            if not dry_run:
                os.replace(tmp_path, dest)
                tmp_path = None
            return f"_attachments/{candidate}"
        return None
    except ARCHIVE_ERRORS:
        return None
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def rewrite_media(text, mapping):
    """Point markdown link destinations at the copied attachment.

    Bare prose mentions keep the readable filename; the caller adds an
    Attachments list entry for anything not linked inline.
    """
    for name, rel in sorted(mapping.items(), key=lambda kv: -len(kv[0])):
        quoted_rel = quote(rel, safe="/~%._-")
        variants = {name, Path(name).name, quote(name, safe="/~%._-"),
                    quote(Path(name).name, safe="~%._-")}
        for variant in sorted(variants, key=len, reverse=True):
            text = re.sub(
                r"\]\(\s*<?(?:\./)?" + re.escape(variant) +
                r">?(\s+\"[^\"]*\")?\s*\)",
                lambda m: f"]({quoted_rel}{m.group(1) or ''})", text)
    return text


def preserved_notes(existing_text):
    """Notes below the generated marker (first marker wins, so a notes
    section containing the heading itself survives), with a legacy
    fallback for files written before the marker existed."""
    marker = "\n" + NOTES_MARKER
    idx = existing_text.find(marker)
    if idx != -1:
        return existing_text[idx + len(marker):].strip("\n")
    idx = existing_text.rfind("\n" + NOTES_HEADING)
    if idx == -1:
        return ""
    return existing_text[idx + len(NOTES_HEADING) + 1:].strip("\n")


def _norm_text(text):
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text or "")
    return re.sub(r"\s+", " ", text.replace("**", "").replace("`", "")).strip().lower()


def dedupe_entries(entries):
    """Merge the same turn exported more than once.

    Exact duplicates, JSON-vs-HTML renderings of one turn (same
    conversation, instant, and prompt; formatting may differ), and an
    undated copy of a dated turn all merge. JSON sources come first,
    so the JSON rendering is the one kept. Legitimately repeated
    prompts at different times never merge — and neither do distinct
    answers to the same prompt in the same export second (a
    regenerated or repeated turn): within one source file, or with
    no conversation id to prove it is the same conversation, a
    different answer is a different turn and is kept. Only a copy
    from another source file (the other rendering of the same
    export) may merge on conversation + instant + prompt alone.
    """
    kept, by_dated, by_content = [], {}, {}

    def merge_into(target, entry):
        target["media"] |= entry["media"]
        for field in ("prompt", "response", "time", "url"):
            if not target.get(field) and entry.get(field):
                target[field] = entry[field]

    def same_turn(candidate, entry, cid):
        cand_resp = _norm_text(candidate["response"])
        resp = _norm_text(entry["response"])
        if not cand_resp or not resp or cand_resp == resp:
            return True
        # Formatting may differ between renderings of one turn, but
        # only another source file can be another rendering; a second
        # distinct answer in the same file is a distinct turn.
        return bool(cid) and candidate.get("source") is not entry.get("source")

    for entry in entries:
        cid = conversation_id(entry["url"])
        prompt_norm = _norm_text(entry["prompt"])
        content_key = (cid, prompt_norm, _norm_text(entry["response"]))
        dated_key = None
        if entry["time"] and prompt_norm:
            dated_key = (cid, entry["time"].astimezone(timezone.utc).isoformat(),
                         prompt_norm)
        target = None
        if dated_key:
            for candidate in by_dated.get(dated_key, ()):
                if same_turn(candidate, entry, cid):
                    target = candidate
                    break
        if target is None and (not entry["time"] or content_key in by_content):
            # Undated copy of a known turn (or dated copy of an undated
            # one): same conversation + prompt + response.
            candidate = by_content.get(content_key)
            if candidate is not None and (not entry["time"]
                                          or not candidate["time"]):
                target = candidate
        if target is not None:
            merge_into(target, entry)
            if target["time"] and prompt_norm:
                siblings = by_dated.setdefault(
                    (cid, target["time"].astimezone(timezone.utc).isoformat(),
                     prompt_norm), [])
                if not any(s is target for s in siblings):
                    siblings.append(target)
            continue
        kept.append(entry)
        if dated_key:
            by_dated.setdefault(dated_key, []).append(entry)
        if cid and prompt_norm:
            by_content.setdefault(content_key, entry)
    return kept, len(entries) - len(kept)


def existing_generated(out, archive_dir):
    """Index generated files by conversation_id, in the archive folder,
    the default account-0 folder (copies from a run without
    --account-email), and the output root (pre-layout copies), for
    notes carry-over and duplicate removal. Foreign files are never
    indexed."""
    index = defaultdict(list)
    for folder in (archive_dir, out / ARCHIVE_SUBDIR, out):
        try:
            children = sorted(folder.iterdir()) if folder.is_dir() else []
        except OSError:
            children = []
        for path in children:
            if path.suffix != ".md" or path.is_symlink() or not path.is_file():
                continue
            try:
                with path.open(encoding="utf-8", errors="replace") as handle:
                    head = handle.read(4000)
            except OSError:
                continue
            if "source: google-takeout" not in head:
                continue
            m = re.search(r"^conversation_id:\s*\"?([^\"\n]+)\"?\s*$", head, re.M)
            if m:
                index[m.group(1).strip()].append(path)
    return index


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert a Google Takeout Gemini Apps export to Markdown. "
                    "Writes under <output>/gemini/<account>/ — the account "
                    "email folder Keepsake syncs into when --account-email "
                    "is given, else gemini/account-0/.")
    parser.add_argument("export", help="Takeout .zip, folder, MyActivity.json, "
                                       "or MyActivity.html")
    parser.add_argument("output", nargs="?", default="Keepsake",
                        help="archive (base) output folder (default: "
                             "Keepsake); files land in "
                             "<output>/gemini/<account>/")
    parser.add_argument("--account-email", metavar="EMAIL",
                        help="Google account email for this export; files "
                             "land in <output>/gemini/<email>/, the same "
                             "folder Keepsake syncs that account into. "
                             "Without it, files land in "
                             "<output>/gemini/account-0/.")
    parser.add_argument("--dry-run", action="store_true",
                        help="report what would be written; write nothing")
    parser.add_argument("--force", action="store_true",
                        help="overwrite existing files not generated by this script")
    parser.add_argument("--version", action="version",
                        version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    segment = "account-0"
    if args.account_email is not None:
        segment = account_segment(args.account_email)
        if segment is None:
            parser.error(
                f"--account-email {args.account_email!r} is not a usable "
                "email address for a folder name; pass the Google "
                "account email for this export, e.g. you@example.com")
    src = Path(args.export).expanduser()
    out = Path(args.output).expanduser()
    archive_dir = out / "gemini" / segment
    try:
        src_resolved, out_resolved = src.resolve(), out.resolve()
    except OSError:
        src_resolved = out_resolved = None
    if src_resolved and out_resolved and (
            out_resolved == src_resolved or src_resolved in out_resolved.parents
            or (src.is_dir() and out_resolved in src_resolved.parents)):
        print("Output folder must not be inside, or contain, the export.",
              file=sys.stderr)
        return 1
    for component in (out / "gemini", archive_dir):
        if component.is_symlink():
            print(f"{component} is a symlink; refusing to write through it.",
                  file=sys.stderr)
            return 1

    warnings = []
    sources, skipped = discover(src, warnings)
    entries = []
    for source in sources:
        for entry in source.entries:
            entry = dict(entry, source=source)
            entries.append(entry)
    entries, duplicates = dedupe_entries(entries)
    # Dated turns in time order; undated turns after them, in export
    # order, instead of pretending they happened at the dawn of time.
    entries = sorted(entries, key=lambda e: (
        e["time"] is None,
        e["time"] or datetime.min.replace(tzinfo=timezone.utc)))
    if not entries:
        for warning in warnings:
            print(f"warning: {warning}", file=sys.stderr)
        print("No Gemini turns found. Check you exported "
              "My Activity -> Gemini Apps (JSON recommended).", file=sys.stderr)
        return 1

    groups = {}
    for entry in entries:
        cid = conversation_id(entry["url"])
        if cid:
            key = cid
        elif entry["time"]:
            key = "day:" + entry["time"].astimezone().strftime("%Y-%m-%d")
        else:
            # Undated, URL-less turns are not one conversation; give
            # each its own stable file instead of a mixed mega-file.
            digest = hashlib.sha256(
                (entry["prompt"] + "\0" + entry["response"]).encode(
                    "utf-8", "replace")).hexdigest()[:12]
            key = f"undated:{digest}"
        groups.setdefault(key, []).append(entry)

    if not args.dry_run:
        try:
            archive_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            print(f"Could not create output folder {archive_dir}: {exc}",
                  file=sys.stderr)
            return 1
        if not archive_dir.is_dir():
            print(f"Output {archive_dir} is not a folder.", file=sys.stderr)
            return 1

    prior = existing_generated(out, archive_dir)
    written = unchanged = conflicts = media_copied = media_missing = 0
    removed_duplicates = 0
    media_cache, planned = {}, {}
    for key, turns in groups.items():
        dated = [e for e in turns if e["time"]]
        first_dated = dated[0] if dated else None
        is_day = key.startswith("day:")
        is_undated = key.startswith("undated:")
        title_source = first_dated or turns[0]
        title = (f"Gemini chats {key[4:]}" if is_day
                 else slug_title(title_source["prompt"]))
        date = (first_dated["time"].astimezone().strftime("%Y-%m-%d")
                if first_dated else "undated")
        cid = ("takeout-" + key[4:] if is_day
               else "takeout-undated-" + key[8:] if is_undated else key)
        url = next((e["url"] for e in turns if e["url"]), None)
        lines = ["---", "platform: gemini", f"conversation_id: {cid}",
                 f"title: {json.dumps(title, ensure_ascii=False)}"]
        if url:
            lines.append(f"url: {json.dumps(url)}")
        if dated:
            lines.append(f"created_at: {dated[0]['time'].astimezone(timezone.utc):%Y-%m-%dT%H:%M:%SZ}")
            lines.append(f"updated_at: {dated[-1]['time'].astimezone(timezone.utc):%Y-%m-%dT%H:%M:%SZ}")
        lines += ["source: google-takeout", "---", "", f"# {title}", ""]
        for entry in turns:
            refs = entry["source"].resolve_refs(
                entry["media"], entry["prompt"], entry["response"])
            mapping = {}
            for name in sorted(refs):
                cache_key = (id(entry["source"]), name)
                if cache_key not in media_cache:
                    media_cache[cache_key] = copy_media(
                        entry["source"], name, archive_dir / "_attachments",
                        args.force, args.dry_run, planned=planned,
                        fallback_path=out / "_attachments" / Path(name).name)
                    if media_cache[cache_key]:
                        media_copied += 1
                    else:
                        media_missing += 1
                rel = media_cache[cache_key]
                if rel:
                    mapping[name] = rel
            prompt = rewrite_media(entry["prompt"] or "*(no prompt text)*", mapping)
            response = rewrite_media(entry["response"] or "*(no response recorded)*",
                                     mapping)
            stamp = (entry["time"].astimezone().strftime("%Y-%m-%d %H:%M:%S")
                     if entry["time"] else "unknown time")
            lines += [f"## Turn · {stamp}", "", "**User**", "", prompt, "",
                      "**Assistant**", "", response, ""]
            unlinked = [(name, rel) for name, rel in mapping.items()
                        if f"]({quote(rel, safe='/~%._-')})" not in prompt + response]
            if unlinked:
                lines += ["**Attachments**", ""]
                for name, rel in sorted(unlinked):
                    lines.append(f"- [{escape_alt(Path(name).name)}]"
                                 f"({quote(rel, safe='/~%._-')})")
                lines.append("")
        fname = safe_filename(title, date, cid)
        dest = archive_dir / fname
        if dest.is_symlink():
            warnings.append(f"{dest}: skipped, it is a symlink")
            conflicts += 1
            continue
        # Notes from every generated copy of this conversation (dest,
        # renamed predecessors, pre-layout root copies), merged once.
        note_blocks = []
        for old in prior.get(cid, []):
            try:
                notes = preserved_notes(old.read_text(
                    encoding="utf-8", errors="replace"))
            except OSError:
                notes = ""
            if notes and notes not in note_blocks:
                note_blocks.append(notes)
        if dest.exists() and dest not in prior.get(cid, []):
            try:
                existing = dest.read_text(encoding="utf-8", errors="replace")
            except OSError as exc:
                warnings.append(f"{dest}: could not read existing file ({exc})")
                conflicts += 1
                continue
            generated = ("source: google-takeout" in existing[:4000]
                         or f"conversation_id: {cid}" in existing[:4000])
            if not generated and not args.force:
                warnings.append(f"{dest}: exists and was not generated by this "
                                "script; skipped (use --force to overwrite)")
                conflicts += 1
                continue
            notes = preserved_notes(existing)
            if notes and notes not in note_blocks:
                note_blocks.append(notes)
        content = "\n".join(
            lines + [NOTES_HEADING, NOTES_MARKER, ""] +
            (["\n\n".join(note_blocks), ""] if note_blocks else []))
        stale = [old for old in prior.get(cid, []) if old != dest]
        if dest.exists() and not args.dry_run:
            try:
                if dest.read_text(encoding="utf-8") == content:
                    unchanged += 1
                    for old in stale:
                        try:
                            old.unlink()
                            removed_duplicates += 1
                        except OSError as exc:
                            warnings.append(f"{old}: could not remove "
                                            f"duplicate ({exc})")
                    continue
            except (OSError, UnicodeDecodeError):
                pass
        if args.dry_run:
            written += 1
            removed_duplicates += len(stale)
            continue
        try:
            atomic_write(dest, content.encode("utf-8", "replace"))
            written += 1
        except OSError as exc:
            warnings.append(f"{dest}: could not write ({exc})")
            conflicts += 1
            continue
        for old in stale:
            try:
                old.unlink()
                removed_duplicates += 1
            except OSError as exc:
                warnings.append(f"{old}: could not remove duplicate ({exc})")

    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    verb = "Would write" if args.dry_run else "Wrote"
    summary = (f"{verb} {written} Markdown files ({len(entries)} turns, "
               f"{media_copied} referenced media files) to {archive_dir}")
    extras = []
    if unchanged:
        extras.append(f"{unchanged} unchanged")
    if removed_duplicates:
        extras.append(f"{removed_duplicates} older duplicate files "
                      f"{'would be ' if args.dry_run else ''}removed")
    if duplicates:
        extras.append(f"{duplicates} duplicate turns merged")
    if skipped:
        extras.append(f"{skipped} non-Gemini entries skipped")
    if media_missing:
        extras.append(f"{media_missing} referenced media files not found beside "
                      "the export")
    if conflicts:
        extras.append(f"{conflicts} files skipped (see warnings)")
    if extras:
        summary += " — " + ", ".join(extras)
    print(summary)
    return 1 if (conflicts or warnings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
