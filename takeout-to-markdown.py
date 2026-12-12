#!/usr/bin/env python3
"""Convert a Google Takeout Gemini Apps activity export to Markdown.

Free companion to Keepsake. Standard library only; runs locally, uploads
nothing.

Usage:
  python3 takeout-to-markdown.py <export> [output-folder] [--dry-run] [--force]

<export> may be a Takeout .zip, an unzipped Takeout folder, or a single
MyActivity.json / MyActivity.html file. In Takeout, chats live under
My Activity -> Gemini Apps (the separate "Gemini" entry is Gems/Scheduled
Actions, not chats). JSON is recommended; HTML (English) also works.

Output: one Markdown file per conversation when the export carries a
conversation URL, otherwise one file per day, in the same
frontmatter/turn format Keepsake writes, ending with a "## Your notes"
section. Re-running preserves anything you wrote under that heading.
Existing files that this script did not generate are never overwritten
unless --force is given. Only media files actually referenced by a chat
are copied to _attachments/; symlinks are never followed.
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
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

__version__ = "1.1.0"

MEDIA_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".mov",
              ".mp3", ".wav", ".m4a", ".ogg", ".pdf"}
MAX_TEXT_BYTES = 1 << 30          # a MyActivity file larger than this is not one
MAX_MEDIA_BYTES = 2 << 30
NOTES_HEADING = "## Your notes"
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
MEDIA_NAME_RE = re.compile(
    r"[^\s<>\"'()\[\]{}|]+\.(?:png|jpe?g|gif|webp|mp4|mov|mp3|wav|m4a|ogg|pdf)",
    re.I)


def clean_text(value):
    """Coerce to str, dropping NULs and bidi/zero-width spoofing controls."""
    if not isinstance(value, str):
        return ""
    return "".join(c for c in value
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
    SKIP_TAGS = {"script", "style", "iframe", "object", "embed", "form",
                 "button", "select", "textarea", "noscript", "svg", "head"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.links, self.in_pre, self.skip = [], [], False, 0
        self.ol_counters = []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP_TAGS:
            self.skip += 1
            return
        if self.skip:
            return
        a = dict(attrs)
        if tag in ("p", "div", "section", "article", "table", "tr"):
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
        elif tag == "code" and not self.in_pre:
            self.out.append("`")
        elif tag == "pre":
            self.in_pre = True
            self.out.append("\n\n```\n")
        elif tag == "a":
            self.links.append(safe_link(a.get("href") or ""))
            if self.links[-1]:
                self.out.append("[")
        elif tag == "img":
            dest = safe_link(a.get("src") or "", image=True)
            if dest:
                self.out.append(f"![{escape_alt(a.get('alt') or '')}]({dest})")

    def handle_endtag(self, tag):
        if tag in self.SKIP_TAGS:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        if tag in ("strong", "b"):
            self.out.append("**")
        elif tag in ("em", "i"):
            self.out.append("*")
        elif tag == "code" and not self.in_pre:
            self.out.append("`")
        elif tag == "pre":
            self.in_pre = False
            self.out.append("\n```\n\n")
        elif tag in ("ol", "ul"):
            if self.ol_counters:
                self.ol_counters.pop()
            self.out.append("\n")
        elif tag == "a":
            dest = self.links.pop() if self.links else None
            if dest:
                self.out.append(f"]({dest})")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)

    def text(self):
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


def parse_time(value):
    """Parse a Takeout timestamp to an aware datetime (UTC if unstated)."""
    if not isinstance(value, str) or not value.strip():
        return None
    value = value.strip()
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
    except ValueError:
        pass
    m = re.match(r"^(.*?)\s+([A-Z]{2,5})$", value)
    if m and m.group(2) in TZ_ABBREVS:
        offset = timezone(timedelta(hours=TZ_ABBREVS[m.group(2)]))
        for fmt in ("%b %d, %Y, %I:%M:%S %p", "%B %d, %Y, %I:%M:%S %p",
                    "%b %d, %Y, %H:%M:%S", "%Y-%m-%d %H:%M:%S"):
            try:
                return datetime.strptime(m.group(1), fmt).replace(tzinfo=offset)
            except ValueError:
                pass
    for fmt in ("%b %d, %Y, %I:%M:%S %p", "%B %d, %Y, %I:%M:%S %p",
                "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, fmt).replace(tzinfo=timezone.utc)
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


def media_refs_from_text(*texts):
    refs = set()
    for text in texts:
        for match in MEDIA_NAME_RE.findall(text or ""):
            name = Path(unquote(match)).name
            if Path(name).suffix.lower() in MEDIA_EXTS:
                refs.add(name)
    return refs


def media_refs_from_value(value):
    """Collect local media filenames from subtitles/attachedFiles shapes."""
    refs = set()
    if isinstance(value, str):
        refs |= media_refs_from_text(value)
    elif isinstance(value, dict):
        for key in ("name", "url", "file", "filename", "path"):
            refs |= media_refs_from_value(value.get(key))
    elif isinstance(value, list):
        for item in value:
            refs |= media_refs_from_value(item)
    return refs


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
        if header == "Gemini" or (any(labels) and
                                  not any("gemini" in l.lower() for l in labels if l)):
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
    suffix = f" ({cid}).md"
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
    def __init__(self, label, entries, media_dir=None, zip_path=None, zip_prefix=""):
        self.label, self.entries = label, entries
        self.media_dir, self.zip_path, self.zip_prefix = media_dir, zip_path, zip_prefix

    def open_media(self, name):
        """Return a binary stream for a referenced media basename, or None.

        Never follows symlinks and never leaves the export folder/member
        directory, whatever the chat text claims the filename is.
        """
        if Path(name).name != name or Path(name).suffix.lower() not in MEDIA_EXTS:
            return None
        if self.zip_path is not None:
            member = self.zip_prefix + name
            try:
                with zipfile.ZipFile(self.zip_path) as archive:
                    info = archive.getinfo(member)
                    if info.file_size > MAX_MEDIA_BYTES:
                        return None
                    return _ZipMemberStream(self.zip_path, member)
            except (KeyError, zipfile.BadZipFile, RuntimeError):
                return None
        if self.media_dir is None:
            return None
        candidate = self.media_dir / name
        try:
            if candidate.is_symlink() or not candidate.is_file():
                return None
            if candidate.resolve().parent != self.media_dir.resolve():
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
        self.stream.close()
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
        except (ValueError, json.JSONDecodeError) as exc:
            warnings.append(f"{label}: could not parse ({exc})")
            return
        skipped += skip
        sources.append(Source(label, entries, **media_kw))

    if src.is_file() and src.suffix.lower() == ".zip":
        try:
            archive = zipfile.ZipFile(src)
        except zipfile.BadZipFile:
            warnings.append(f"{src}: not a readable zip file")
            return sources, skipped
        with archive:
            names = [n for n in archive.namelist()
                     if Path(n).name.lower() in ("myactivity.json", "myactivity.html",
                                                 "myactivity.htm")]
            json_names = [n for n in names if n.lower().endswith(".json")]
            for name in sorted(json_names or names):
                prefix = name[:len(name) - len(Path(name).name)]
                try:
                    with archive.open(name) as stream:
                        text = read_capped(stream)
                except (ValueError, RuntimeError, zipfile.BadZipFile) as exc:
                    warnings.append(f"{src}!{name}: could not read ({exc})")
                    continue
                add(f"{src}!{name}", text, name.lower().endswith(".json"),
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
        json_files = [f for f in found if f.suffix.lower() == ".json"]
        for path in sorted(json_files or found):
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


def copy_media(source, name, attachments_dir, force, dry_run):
    """Copy one referenced media file; return its _attachments/ rel path."""
    stream = source.open_media(name)
    if stream is None:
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
        safe_name = re.sub(r'[\\/:*?"<>|\x00-\x1f\x7f]', "-", name).strip(" .") or "attachment"
        stem, ext = Path(safe_name).stem, Path(safe_name).suffix
        candidates = [safe_name, f"{stem}-{digest.hexdigest()[:8]}{ext}",
                      f"{stem}-{digest.hexdigest()}{ext}"]
        for candidate in candidates:
            dest = attachments_dir / candidate
            if dest.is_symlink():
                continue
            if dest.exists():
                try:
                    if _hash_file(dest) == digest.hexdigest():
                        return f"_attachments/{candidate}"
                except OSError:
                    continue
                if not force:
                    continue
            if not dry_run:
                os.replace(tmp_path, dest)
                tmp_path = None
            return f"_attachments/{candidate}"
        return None
    except OSError:
        return None
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def rewrite_media(text, mapping):
    for name, rel in sorted(mapping.items(), key=lambda kv: -len(kv[0])):
        quoted_rel = quote(rel, safe="/~%._-")
        for variant in {name, quote(name, safe="~._-")}:
            text = text.replace(f"](./{variant})", f"]({quoted_rel})")
            text = re.sub(r"(?<![\w.\-/])" + re.escape(variant) + r"(?![\w.\-])",
                          quoted_rel, text)
    return text


def preserved_notes(existing_text):
    idx = existing_text.rfind("\n" + NOTES_HEADING)
    if idx == -1:
        return ""
    return existing_text[idx + len(NOTES_HEADING) + 1:].strip("\n")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert a Google Takeout Gemini Apps export to Markdown.")
    parser.add_argument("export", help="Takeout .zip, folder, MyActivity.json, "
                                       "or MyActivity.html")
    parser.add_argument("output", nargs="?", default="Keepsake",
                        help="output folder (default: Keepsake)")
    parser.add_argument("--dry-run", action="store_true",
                        help="report what would be written; write nothing")
    parser.add_argument("--force", action="store_true",
                        help="overwrite existing files not generated by this script")
    parser.add_argument("--version", action="version",
                        version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    src = Path(args.export).expanduser()
    out = Path(args.output).expanduser()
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

    warnings = []
    sources, skipped = discover(src, warnings)
    entries = []
    for source in sources:
        for entry in source.entries:
            entry = dict(entry, source=source)
            entries.append(entry)
    # De-duplicate the same turn exported more than once, merging media refs.
    deduped = {}
    for entry in entries:
        key = (conversation_id(entry["url"]),
               entry["time"].isoformat() if entry["time"] else None,
               entry["prompt"], entry["response"])
        if key in deduped:
            deduped[key]["media"] |= entry["media"]
        else:
            deduped[key] = entry
    duplicates = len(entries) - len(deduped)
    entries = sorted(deduped.values(),
                     key=lambda e: e["time"] or datetime.min.replace(tzinfo=timezone.utc))
    if not entries:
        for warning in warnings:
            print(f"warning: {warning}", file=sys.stderr)
        print("No Gemini turns found. Check you exported "
              "My Activity -> Gemini Apps (JSON recommended).", file=sys.stderr)
        return 1

    groups = defaultdict(list)
    for entry in entries:
        cid = conversation_id(entry["url"])
        day = entry["time"].astimezone().strftime("%Y-%m-%d") if entry["time"] else "undated"
        groups[cid or f"day:{day}"].append(entry)

    if not args.dry_run:
        try:
            out.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            print(f"Could not create output folder {out}: {exc}", file=sys.stderr)
            return 1
        if not out.is_dir():
            print(f"Output {out} is not a folder.", file=sys.stderr)
            return 1

    written = unchanged = conflicts = media_copied = media_missing = 0
    media_cache = {}
    for key, turns in groups.items():
        first, last = turns[0], turns[-1]
        is_day = key.startswith("day:")
        title = f"Gemini chats {key[4:]}" if is_day else slug_title(first["prompt"])
        date = first["time"].astimezone().strftime("%Y-%m-%d") if first["time"] else "undated"
        cid = "takeout-" + key[4:] if is_day else key
        lines = ["---", "platform: gemini", f"conversation_id: {cid}",
                 f"title: {json.dumps(title, ensure_ascii=False)}"]
        if first["url"]:
            lines.append(f"url: {json.dumps(first['url'])}")
        for label, entry in (("created_at", first), ("updated_at", last)):
            if entry["time"]:
                lines.append(f"{label}: {entry['time'].astimezone(timezone.utc):%Y-%m-%dT%H:%M:%SZ}")
        lines += ["source: google-takeout", "---", "", f"# {title}", ""]
        for entry in turns:
            mapping, unlinked = {}, []
            for name in sorted(entry["media"]):
                cache_key = (id(entry["source"]), name)
                if cache_key not in media_cache:
                    media_cache[cache_key] = copy_media(
                        entry["source"], name, out / "_attachments",
                        args.force, args.dry_run)
                    if media_cache[cache_key]:
                        media_copied += 1
                    else:
                        media_missing += 1
                rel = media_cache[cache_key]
                if rel:
                    mapping[name] = rel
                    if name not in entry["prompt"] and name not in entry["response"]:
                        unlinked.append((name, rel))
            prompt = rewrite_media(entry["prompt"] or "*(no prompt text)*", mapping)
            response = rewrite_media(entry["response"] or "*(no response recorded)*",
                                     mapping)
            stamp = (entry["time"].astimezone().strftime("%Y-%m-%d %H:%M:%S")
                     if entry["time"] else "unknown time")
            lines += [f"## Turn · {stamp}", "", "**User**", "", prompt, "",
                      "**Assistant**", "", response, ""]
            if unlinked:
                lines += ["**Attachments**", ""]
                for name, rel in unlinked:
                    lines.append(f"- [{escape_alt(name)}]({quote(rel, safe='/~%._-')})")
                lines.append("")
        fname = safe_filename(title, date, cid)
        dest = out / fname
        notes = ""
        if dest.is_symlink():
            warnings.append(f"{dest}: skipped, it is a symlink")
            conflicts += 1
            continue
        if dest.exists():
            try:
                existing = dest.read_text(encoding="utf-8", errors="replace")
            except OSError as exc:
                warnings.append(f"{dest}: could not read existing file ({exc})")
                conflicts += 1
                continue
            generated = ("source: google-takeout" in existing[:2000]
                         or f"conversation_id: {cid}" in existing[:2000])
            if not generated and not args.force:
                warnings.append(f"{dest}: exists and was not generated by this "
                                "script; skipped (use --force to overwrite)")
                conflicts += 1
                continue
            notes = preserved_notes(existing)
        content = "\n".join(lines + [NOTES_HEADING, ""] +
                            ([notes, ""] if notes else []))
        if dest.exists() and not args.dry_run:
            try:
                if dest.read_text(encoding="utf-8") == content:
                    unchanged += 1
                    continue
            except (OSError, UnicodeDecodeError):
                pass
        if args.dry_run:
            written += 1
            continue
        try:
            atomic_write(dest, content.encode("utf-8"))
            written += 1
        except OSError as exc:
            warnings.append(f"{dest}: could not write ({exc})")
            conflicts += 1

    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    verb = "Would write" if args.dry_run else "Wrote"
    summary = (f"{verb} {written} Markdown files ({len(entries)} turns, "
               f"{media_copied} referenced media files) to {out}")
    extras = []
    if unchanged:
        extras.append(f"{unchanged} unchanged")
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
