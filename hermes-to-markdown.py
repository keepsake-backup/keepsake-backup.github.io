#!/usr/bin/env python3
"""Convert Hermes Agent sessions and memory to Markdown.

Free companion to Keepsake. Standard library only; runs locally,
uploads nothing, and never modifies the Hermes data it reads.

Usage:
  python3 hermes-to-markdown.py [hermes-home] [output-folder]
      [--dry-run] [--force]

<hermes-home> defaults to $HERMES_HOME or ~/.hermes. It may also be
a state.db file, a `hermes backup` .zip, or a
`hermes sessions export` .jsonl file.

Hermes stores every conversation (CLI and gateway platforms such as
Telegram/Discord) in <home>/state.db (SQLite: sessions + messages),
persona in SOUL.md, curated memory in memories/MEMORY.md and
memories/USER.md, and skills as skills/**/SKILL.md. Named profiles
under profiles/<name>/ each have their own home and are converted
to hermes/profile-<name>/ (a short hash is appended when the name
is not already a plain slug, so distinct profiles whose names
slugify alike never merge); the default profile goes to
hermes/account-0/.

Output: one Markdown file per session plus an _account.md snapshot
(SOUL.md, memory files, skill list) and copies of SKILL.md files.
Secrets are never copied: .env, auth.json, config.yaml, logs, cron
state, and gateway routing are excluded by design, and common
credential patterns inside transcripts are redacted. Filename dates
and turn headings use local time; frontmatter timestamps stay UTC.
Files end with a "## Your notes" section; re-running preserves notes
(distinct notes in older and newer copies merge) and replaces older
generated copies only after the new file is written. Existing files
this script did not generate are never overwritten unless --force
is given. Symlinks are never
followed and archive paths that escape the input are refused. Odd
field types, SQLite BLOB values in text columns, and lone surrogates
(legal in JSON) are cleaned rather than crashing the conversion, and
an unwritable output folder is a clean error. A backup zip carrying
two different files under one name is refused rather than silently
keeping the second. Messages that cannot
be exported (unsupported shape, or pointing at a session that is not
in the export) are counted in the summary instead of vanishing
silently; a bare-string or content-parts message is kept as an
unknown-role turn.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sqlite3
import sys
import tempfile
import unicodedata
import zipfile
import zlib
from datetime import datetime, timezone
from pathlib import Path

__version__ = "1.0.6"
MAX_DB_BYTES = 2 << 30
MAX_FILE_BYTES = 64 << 20
MAX_JSONL_BYTES = 1 << 30
NOTES_HEADING = "## Your notes"
NOTES_MARKER = "<!-- keepsake:notes -->"
GENERATED_MARKER = "<!-- keepsake:generated hermes -->"
WINDOWS_RESERVED = {"con", "prn", "aux", "nul"} | {
    f"{p}{n}" for p in ("com", "lpt") for n in range(1, 10)}
ARCHIVE_ERRORS = (OSError, EOFError, RuntimeError, NotImplementedError,
                  zipfile.BadZipFile, zlib.error)
# Files that must never reach the archive, wherever they appear.
SECRET_NAMES = {".env", "auth.json", "config.yaml", "config.yml",
                "credentials.json", ".credentials.json"}
SECRET_PATTERNS = [
    (re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"), "[redacted]"),
    (re.compile(r"\b(?:ghp|gho|github_pat)_[A-Za-z0-9_]{16,}\b"), "[redacted]"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"), "[redacted]"),
    (re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{16,}"), "Bearer [redacted]"),
    (re.compile(r"(?i)\b(api[_-]?key|access[_-]?token|auth[_-]?token|"
                r"password|secret)\b(\s*[:=]\s*)[^\s\"',}]{8,}"),
     r"\1\2[redacted]"),
]


class ExportError(Exception):
    pass


def redact(text):
    for pattern, replacement in SECRET_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


def clean_text(value):
    """Str with lone surrogates replaced; bytes decoded; else "".

    Lone surrogates are legal in JSON (e.g. "\ud800" from a truncated
    emoji) but crash every later UTF-8 encode, and SQLite can hand
    back BLOB bytes for a text column; one bad field must not lose
    the whole conversion.
    """
    if isinstance(value, bytes):
        value = value.decode("utf-8", "replace")
    if not isinstance(value, str):
        return ""
    return "".join("\ufffd" if 0xD800 <= ord(c) <= 0xDFFF else c
                   for c in value)


def clean_title(text, fallback):
    title = re.sub(r"\s+", " ", clean_text(text)).strip()
    title = re.sub(r"[#>*_`\[\]]", "", title)[:80].strip(" .-")
    return title or fallback


def slug(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-").lower()
    if text in WINDOWS_RESERVED:
        text += "-file"
    return text[:60] or "chat"


def yaml_quote(value):
    if not isinstance(value, (str, bytes)):
        value = str(value)
    return json.dumps(clean_text(value), ensure_ascii=False)


def epoch_to_dt(value):
    try:
        return datetime.fromtimestamp(float(value), tz=timezone.utc)
    except (TypeError, ValueError, OSError, OverflowError):
        return None


def parse_time(value):
    """Accept epoch seconds (state.db) or ISO strings (JSONL export)."""
    if isinstance(value, (int, float)):
        return epoch_to_dt(value)
    if isinstance(value, str) and value:
        try:
            return epoch_to_dt(float(value))
        except ValueError:
            pass
        try:
            moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=timezone.utc)
        return moment.astimezone(timezone.utc)
    return None


def local_time(moment):
    """Local rendering of a UTC moment; absurd years (1/9999) can
    overflow astimezone(), so fall back to the moment itself
    rather than crashing the conversion."""
    try:
        return moment.astimezone()
    except (OverflowError, OSError, ValueError):
        return moment


def content_text(content):
    """Message content: plain text, or OpenAI-style part lists as JSON."""
    if content is None:
        return ""
    if isinstance(content, bytes):
        content = content.decode("utf-8", "replace")
    if not isinstance(content, str):
        content = json.dumps(content, ensure_ascii=False, default=str)
    content = clean_text(content)
    stripped = content.strip()
    if stripped.startswith("[") or stripped.startswith("{"):
        try:
            parsed = json.loads(stripped)
        except json.JSONDecodeError:
            return content
        parts = parsed if isinstance(parsed, list) else [parsed]
        texts = []
        for part in parts:
            if isinstance(part, str):
                texts.append(clean_text(part))
            elif isinstance(part, dict):
                kind = clean_text(part.get("type"))
                if isinstance(part.get("text"), str):
                    texts.append(clean_text(part["text"]))
                elif kind in ("image_url", "image", "input_image"):
                    texts.append("[image attachment]")
                elif kind in ("audio", "input_audio"):
                    texts.append("[audio attachment]")
                elif kind:
                    texts.append(f"[{kind} attachment]")
        if texts:
            return "\n\n".join(texts)
    return content


def render_tool_calls(raw):
    if not raw:
        return ""
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", "replace")
    try:
        calls = json.loads(raw) if isinstance(raw, str) else raw
    except json.JSONDecodeError:
        return ""
    if isinstance(calls, dict):
        calls = [calls]
    lines = []
    for call in calls if isinstance(calls, list) else []:
        if not isinstance(call, dict):
            continue
        fn = call.get("function") if isinstance(call.get("function"), dict) else {}
        name = clean_text(str(fn.get("name") or call.get("name")
                              or "tool"))
        args = fn.get("arguments", call.get("arguments", ""))
        if isinstance(args, bytes):
            args = args.decode("utf-8", "replace")
        if not isinstance(args, str):
            args = json.dumps(args, ensure_ascii=False, default=str)
        args = clean_text(args)
        lines.append(f"- Tool call: `{name}`")
        if args and args != "{}":
            lines.append(f"  Arguments: `{redact(args)[:2000]}`")
    return "\n".join(lines)


def render_session(session, messages):
    """session/messages are dicts; returns (filename, markdown, digest)."""
    raw_id = session.get("id") or session.get("session_id")
    if isinstance(raw_id, (str, int)) and not isinstance(raw_id, bool) \
            and str(raw_id).strip():
        sid = clean_text(str(raw_id))
        digest = hashlib.sha256(sid.encode()).hexdigest()[:12]
    else:
        # No real id is not an identity. Hashing a shared
        # "unknown" placeholder gave every id-less session the
        # same filename digest, and the older-copy cleanup in
        # write_generated then deleted each earlier id-less
        # session when the next one was written. Derive the
        # digest from the session content instead: distinct
        # sessions get distinct files, and re-converting the
        # same export still lands on the same file.
        sid = "unknown"
        canonical = json.dumps(
            {"session": {k: v for k, v in session.items()
                         if k != "messages"},
             "messages": messages},
            sort_keys=True, ensure_ascii=False, default=str)
        digest = hashlib.sha256(
            canonical.encode("utf-8", "surrogatepass")).hexdigest()[:12]
    first_user = next((content_text(m.get("content")) for m in messages
                       if m.get("role") == "user"), "")
    title = clean_title(session.get("title") or first_user, "Hermes chat")
    created = parse_time(session.get("started_at")) or \
        (parse_time(messages[0].get("timestamp")) if messages else None)
    updated = parse_time(session.get("ended_at")) or \
        (parse_time(messages[-1].get("timestamp")) if messages else created)
    compacted = sum(1 for m in messages if m.get("compacted"))
    lines = [
        "---",
        "platform: hermes",
        f"conversation_id: {yaml_quote(sid)}",
        f"title: {yaml_quote(title)}",
    ]
    if created:
        lines.append(f"created_at: {created.strftime('%Y-%m-%dT%H:%M:%SZ')}")
    if updated:
        lines.append(f"updated_at: {updated.strftime('%Y-%m-%dT%H:%M:%SZ')}")
    for key in ("source", "model", "parent_session_id"):
        if session.get(key):
            lines.append(f"{key}: {yaml_quote(session[key])}")
    lines += [
        "tags: [keepsake, keepsake/hermes]",
        f"message_count: {len(messages)}",
    ]
    if compacted:
        lines.append(f"compacted_message_count: {compacted}")
    lines += ["---", "", f"# {title}", ""]
    for message in messages:
        role = clean_text(str(message.get("role") or "unknown"))
        who = {"user": "User", "assistant": "Assistant",
               "tool": "Tool", "system": "System"}.get(role, role.title())
        when = parse_time(message.get("timestamp"))
        heading = f"## {who}"
        if when:
            # Headings are local time, like the extension/Takeout;
            # frontmatter above stays UTC.
            heading += f" · {local_time(when):%Y-%m-%d %H:%M:%S}"
        if message.get("tool_name"):
            heading += f" ({clean_text(str(message['tool_name']))})"
        if message.get("compacted"):
            heading += " (compacted)"
        lines += [heading, ""]
        text = redact(content_text(message.get("content"))).strip()
        if text:
            lines += [text, ""]
        calls = render_tool_calls(message.get("tool_calls"))
        if calls:
            lines += [calls, ""]
        if not text and not calls:
            lines += ["[message has no exported text]", ""]
    lines += [GENERATED_MARKER, NOTES_MARKER, NOTES_HEADING, ""]
    date = local_time(created).strftime("%Y-%m-%d") if created else "undated"
    filename = f"{date} {slug(title)} ({digest}).md"
    return filename, "\n".join(lines), digest


def preserved_notes(path):
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""
    marker = text.rfind(NOTES_MARKER)
    if marker == -1:
        return ""
    tail = text[marker + len(NOTES_MARKER):]
    tail = tail.split(NOTES_HEADING, 1)[-1]
    return tail.strip("\n")


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".keepsake-")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(tmp, 0o600)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def write_generated(path, text, force, digest=None):
    try:
        _write_generated(path, text, force, digest)
    except OSError as exc:
        raise ExportError(f"cannot write {path}: {exc}") from exc


def _write_generated(path, text, force, digest=None):
    if path.exists() and not force:
        existing = path.read_bytes().decode("utf-8", "replace")
        if GENERATED_MARKER not in existing:
            raise ExportError(
                f"refusing to overwrite a file this script did not "
                f"generate: {path} (use --force)")
    # Older generated copies of the same session (title or filename
    # date may change between runs, e.g. a copy written under UTC
    # rerun in a local timezone). Their notes merge with the current
    # file's — distinct blocks all survive, identical ones once —
    # and they are removed only after the new file is safely
    # written, so a refused or failed write loses nothing.
    note_blocks = []

    def add_notes(candidate):
        notes = preserved_notes(candidate)
        if notes and notes not in note_blocks:
            note_blocks.append(notes)

    older = []
    if digest and path.parent.is_dir():
        for old in sorted(path.parent.glob(f"*({digest}).md")):
            if old == path:
                continue
            try:
                if path.exists() and old.samefile(path):
                    continue  # case-folded twin of the target itself
            except OSError:
                pass
            if GENERATED_MARKER in old.read_bytes().decode(
                    "utf-8", "replace"):
                older.append(old)
                add_notes(old)
    if path.exists():
        add_notes(path)
    if note_blocks:
        text = text.rstrip("\n") + "\n" + "\n\n".join(note_blocks) + "\n"
    atomic_write(path, text.encode("utf-8"))
    for old in older:
        old.unlink()


def table_columns(conn, table):
    return {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}


def read_state_db(db_path):
    """Return ([(session, [messages])], orphan_message_count)."""
    try:
        db_size = db_path.stat().st_size
    except OSError as exc:
        raise ExportError(f"cannot read state.db: {exc}") from exc
    if db_size > MAX_DB_BYTES:
        raise ExportError(f"state.db is implausibly large: {db_path}")
    with tempfile.TemporaryDirectory(prefix="keepsake-hermes-") as tmp:
        # Copy db + WAL sidecars so a running Hermes (WAL mode) is
        # read consistently and the original is never modified.
        copy = Path(tmp) / "state.db"
        try:
            shutil.copyfile(db_path, copy)
            for suffix in ("-wal", "-shm"):
                sidecar = db_path.with_name(db_path.name + suffix)
                if sidecar.is_file() and not sidecar.is_symlink():
                    shutil.copyfile(sidecar, Path(str(copy) + suffix))
        except OSError as exc:
            raise ExportError(f"cannot read state.db: {exc}") from exc
        conn = sqlite3.connect(f"file:{copy}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            session_cols = table_columns(conn, "sessions")
            message_cols = table_columns(conn, "messages")
            if not session_cols or not message_cols:
                raise ExportError(
                    "state.db has no sessions/messages tables — "
                    "is this a Hermes home?")
            s_wanted = [c for c in ("id", "source", "model", "title",
                                    "parent_session_id", "started_at",
                                    "ended_at") if c in session_cols]
            m_wanted = [c for c in ("session_id", "role", "content",
                                    "tool_calls", "tool_name", "timestamp",
                                    "active", "compacted")
                        if c in message_cols]
            sessions = [dict(r) for r in conn.execute(
                f"SELECT {', '.join(s_wanted)} FROM sessions "
                "ORDER BY started_at" if "started_at" in session_cols
                else f"SELECT {', '.join(s_wanted)} FROM sessions")]
            order = "id" if "id" in message_cols else "timestamp"
            by_session = {}
            for row in conn.execute(
                    f"SELECT {', '.join(m_wanted)} FROM messages "
                    f"ORDER BY {order}"):
                message = dict(row)
                by_session.setdefault(message.get("session_id"),
                                      []).append(message)
        except sqlite3.Error as exc:
            raise ExportError(f"cannot read state.db: {exc}") from exc
        finally:
            conn.close()
    def matches(key, sid):
        # A session id stored as TEXT in one table and INTEGER in
        # the other is the same session; exact match alone would
        # orphan every message of such a session.
        return key == sid or (key is not None and sid is not None
                              and str(key) == str(sid))

    result = []
    matched = set()
    for session in sessions:
        sid = session.get("id")
        messages = []
        for key, rows in by_session.items():
            if matches(key, sid):
                matched.add(key)
                messages.extend(rows)
        # In-place compaction archives old rows (active=0) and keeps
        # the retained context active; exporting both duplicates
        # turns. Prefer active rows when any exist.
        if any(m.get("active") for m in messages):
            messages = [m for m in messages if m.get("active")]
        result.append((session, messages))
    # Messages pointing at a session that is not in the database
    # (deleted session, partial export) are not exported — but
    # they must not vanish silently either.
    orphans = sum(len(rows) for key, rows in by_session.items()
                  if key not in matched)
    return result, orphans


def read_jsonl_export(path):
    try:
        export_size = path.stat().st_size
    except OSError as exc:
        raise ExportError(f"cannot read sessions export: {exc}") from exc
    if export_size > MAX_JSONL_BYTES:
        raise ExportError(f"sessions export is implausibly large: {path}")
    result = []
    skipped = 0
    try:
        handle = path.open(encoding="utf-8")
    except OSError as exc:
        raise ExportError(f"cannot read sessions export: {exc}") from exc
    with handle:
        for number, line in enumerate(handle, 1):
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ExportError(
                    f"line {number} is not valid JSON: {exc}") from exc
            if not isinstance(record, dict):
                raise ExportError(f"line {number} has an unsupported shape")
            session = record.get("session") if isinstance(
                record.get("session"), dict) else record
            messages = record.get("messages")
            if not isinstance(messages, list):
                raise ExportError(
                    f"line {number} has no messages list — expected a "
                    "`hermes sessions export` JSONL file")
            kept = []
            for message in messages:
                if isinstance(message, dict):
                    kept.append(message)
                elif isinstance(message, (str, list)):
                    # Bare text / content parts still carry the
                    # turn; keep it under an unknown role.
                    kept.append({"role": "unknown",
                                 "content": message})
                else:
                    # No usable content (number, null, bool):
                    # counted in the summary, never silent.
                    skipped += 1
            result.append((session, kept))
    if not result:
        raise ExportError("sessions export contains no sessions")
    return result, skipped


def safe_member_name(name):
    if not isinstance(name, str) or not name:
        raise ExportError("archive contains an unnamed file")
    name = name.replace("\\", "/")
    parts = [p for p in name.split("/") if p not in ("", ".")]
    if name.startswith("/") or ".." in parts or not parts:
        raise ExportError(f"unsafe path in archive: {name!r}")
    return "/".join(parts)


def extract_backup_zip(source, tmp):
    """Extract only what the converter reads from a hermes backup zip."""
    root = Path(tmp)
    seen = {}
    try:
        with zipfile.ZipFile(source) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                name = safe_member_name(info.filename)
                base = name.rsplit("/", 1)[-1]
                wanted = (
                    base == "state.db" or base in ("SOUL.md", "MEMORY.md",
                                                   "USER.md", "SKILL.md")
                    or base.startswith("state.db-"))
                if not wanted or base in SECRET_NAMES:
                    continue
                if info.file_size > MAX_DB_BYTES:
                    raise ExportError(f"file too large in archive: {name}")
                data = zf.read(info)
                # A second, different file under one member name
                # (or "./a" vs "a" normalizing alike) would silently
                # overwrite the first extraction — half the backup
                # gone with exit 0. Identical copies are harmless;
                # distinct ones are ambiguous, so refuse loudly.
                digest = hashlib.sha256(data).hexdigest()
                if name in seen:
                    if seen[name] != digest:
                        raise ExportError(
                            f"backup contains two different files named "
                            f"{name!r} — re-create the backup and try again")
                    continue
                seen[name] = digest
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
    except ARCHIVE_ERRORS as exc:
        raise ExportError(f"cannot read backup zip: {exc}") from exc
    return root


def profile_segment(name):
    """Output folder for a named profile.

    Slugifying alone merges distinct profiles: "My Bot", "my-bot"
    and "my_bot" all became profile-my-bot, non-ASCII names both
    became profile-chat, and long names differing past the slug
    cut collided — sessions and snapshots overwrote each other.
    A name that already is its slug keeps the plain folder;
    anything slugified lossily carries a hash of the raw name.
    Plain names cannot contain "~", so they cannot mimic a
    hashed segment.
    """
    base = slug(name)
    if name == base:
        return f"profile-{base}"
    digest = hashlib.sha256(name.encode("utf-8")).hexdigest()[:16]
    return f"profile-{base.rstrip('-') or 'chat'}~{digest}"


def find_homes(root):
    """[(account_segment, home_dir)] for a Hermes home or backup tree."""
    homes = []
    if (root / "state.db").is_file():
        homes.append(("account-0", root))
    profiles = root / "profiles"
    if profiles.is_dir():
        for profile in sorted(profiles.iterdir()):
            if profile.is_dir() and not profile.is_symlink() \
                    and (profile / "state.db").is_file():
                homes.append((profile_segment(profile.name), profile))
    # Backup zips may nest the home under a top folder (e.g. .hermes/).
    if not homes:
        for db in sorted(root.rglob("state.db")):
            if db.is_symlink():
                continue
            parent = db.parent
            segment = "account-0"
            if parent.parent.name == "profiles":
                segment = profile_segment(parent.name)
            homes.append((segment, parent))
    # Two homes mapping to one segment (e.g. a backup tree nesting
    # two homes) must not merge into one folder and overwrite each
    # other; later duplicates carry a hash of their relative path.
    seen = set()
    unique = []
    for segment, home in homes:
        if segment in seen:
            try:
                rel = home.relative_to(root).as_posix()
            except ValueError:
                rel = str(home)
            digest = hashlib.sha256(rel.encode("utf-8")).hexdigest()[:16]
            segment = f"{segment}~{digest}"
            while segment in seen:
                segment += "~dup"
        seen.add(segment)
        unique.append((segment, home))
    return unique


def read_text_file(path):
    if not path.is_file() or path.is_symlink():
        return None
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            raise ExportError(f"file too large: {path}")
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise ExportError(f"cannot read {path}: {exc}") from exc


def snapshot_account(home, out_dir, force, dry_run):
    """Write _account.md + SKILL.md copies; returns files written."""
    soul = read_text_file(home / "SOUL.md")
    memory = read_text_file(home / "memories" / "MEMORY.md")
    user = read_text_file(home / "memories" / "USER.md")
    skills = []
    skills_root = home / "skills"
    if skills_root.is_dir():
        for skill in sorted(skills_root.rglob("SKILL.md")):
            if skill.is_symlink() or not skill.is_file():
                continue
            rel = skill.relative_to(skills_root)
            if any(part.startswith(".") for part in rel.parts):
                continue
            skills.append((rel, read_text_file(skill)))
    if soul is None and memory is None and user is None and not skills:
        return 0
    lines = ["---", "platform: hermes", 'title: "Hermes account snapshot"',
             "tags: [keepsake, keepsake/hermes]", "---", "",
             "# Hermes account snapshot", ""]
    for heading, text in (("SOUL.md (persona)", soul),
                          ("memories/MEMORY.md", memory),
                          ("memories/USER.md", user)):
        if text is not None:
            lines += [f"## {heading}", "", redact(text).strip(), ""]
    if skills:
        lines += ["## Skills", ""]
        lines += [f"- `{rel.as_posix()}`" for rel, _ in skills]
        lines += ["", "Skill bodies are copied beside this file "
                      "under `skills/`.", ""]
    lines += [GENERATED_MARKER, NOTES_MARKER, NOTES_HEADING, ""]
    written = 0
    if not dry_run:
        write_generated(out_dir / "_account.md", "\n".join(lines), force)
    written += 1
    for rel, text in skills:
        if text is None:
            continue
        target = out_dir / "skills" / rel
        if dry_run:
            written += 1
            continue
        try:
            if target.exists() and not force \
                    and target.read_bytes() != text.encode("utf-8"):
                existing = target.read_bytes().decode("utf-8", "replace")
                if GENERATED_MARKER not in existing:
                    raise ExportError(
                        f"refusing to overwrite a file this script did "
                        f"not generate: {target} (use --force)")
            atomic_write(target, (redact(text).rstrip("\n") +
                                  f"\n\n{GENERATED_MARKER}\n")
                         .encode("utf-8"))
        except OSError as exc:
            raise ExportError(f"cannot write {target}: {exc}") from exc
        written += 1
    return written


def convert_home(home, out_dir, force, dry_run):
    sessions, skipped = read_state_db(home / "state.db")
    written = 0
    for session, messages in sessions:
        filename, text, digest = render_session(session, messages)
        if not dry_run:
            write_generated(out_dir / filename, text, force, digest)
        written += 1
    written += snapshot_account(home, out_dir, force, dry_run)
    return written, len(sessions), skipped


def convert(source, output, force=False, dry_run=False):
    source = Path(source).expanduser()
    out_root = Path(output) / "hermes"
    if source.is_file() and source.suffix == ".jsonl":
        written = 0
        sessions, skipped = read_jsonl_export(source)
        for session, messages in sessions:
            filename, text, digest = render_session(session, messages)
            if not dry_run:
                write_generated(out_root / "account-0" / filename,
                                text, force, digest)
            written += 1
        return written, len(sessions), skipped
    if source.is_file() and source.name.startswith("state.db"):
        written = 0
        sessions, skipped = read_state_db(source)
        for session, messages in sessions:
            filename, text, digest = render_session(session, messages)
            if not dry_run:
                write_generated(out_root / "account-0" / filename,
                                text, force, digest)
            written += 1
        return written, len(sessions), skipped
    if source.is_file() and source.suffix == ".zip":
        with tempfile.TemporaryDirectory(prefix="keepsake-hermes-") as tmp:
            root = extract_backup_zip(source, tmp)
            return convert_tree(root, out_root, force, dry_run)
    if source.is_dir():
        return convert_tree(source, out_root, force, dry_run)
    raise ExportError(
        f"Hermes home not found: {source} (expected a Hermes home "
        "directory with state.db, a state.db file, a `hermes backup` "
        ".zip, or a `hermes sessions export` .jsonl)")


def convert_tree(root, out_root, force, dry_run):
    homes = find_homes(root)
    if not homes:
        raise ExportError(
            f"no state.db found under {root} — is this a Hermes home? "
            "(default ~/.hermes, or $HERMES_HOME)")
    written = sessions_total = skipped_total = 0
    for segment, home in homes:
        count, sessions, skipped = convert_home(
            home, out_root / segment, force, dry_run)
        written += count
        sessions_total += sessions
        skipped_total += skipped
    return written, sessions_total, skipped_total


def default_home():
    return os.environ.get("HERMES_HOME") or str(Path.home() / ".hermes")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert Hermes Agent sessions and memory to Markdown.")
    parser.add_argument("home", nargs="?", default=default_home(),
                        help="Hermes home (default $HERMES_HOME or "
                             "~/.hermes), state.db, backup .zip, or "
                             "sessions-export .jsonl")
    parser.add_argument("output", nargs="?", default="Keepsake",
                        help="base folder (default: Keepsake)")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true",
                        help="overwrite files this script did not generate")
    parser.add_argument("--version", action="version",
                        version=f"hermes-to-markdown {__version__}")
    args = parser.parse_args(argv)
    try:
        written, sessions, skipped = convert(args.home, args.output,
                                             args.force, args.dry_run)
    except (ExportError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    verb = "would write" if args.dry_run else "wrote"
    summary = (f"{verb} {sessions} session file(s) "
               f"({written} file(s) total) under "
               f"{Path(args.output) / 'hermes'}")
    if skipped:
        summary += (f"; {skipped} message(s) skipped "
                    "(unsupported shape or no matching session)")
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
