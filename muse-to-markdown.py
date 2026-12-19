#!/usr/bin/env python3
"""Convert a Muse "Download your agent data" export to Markdown.

Free companion to Keepsake. Standard library only; runs locally, uploads
nothing.

Usage:
  python3 muse-to-markdown.py <export> [output-folder] [--dry-run] [--force]

In Muse: Settings -> Data controls -> Download your agent data.
<export> may be that .zip or the unzipped folder (root manifest.json).

Output: one Markdown file per transcript under <output>/muse/account-0/,
grouped by each turn's transcript_file (the export names no conversation
ids). Workspace files bundled in the export are copied, size-checked
against the manifest, to muse/account-0/workspace/. Workspace paths
that would collide after sanitizing (or by case/Unicode folding on
APFS/NTFS) are kept apart with a "~<hash>" name marker instead of
overwriting each other. Filename dates and turn headings use local
time; frontmatter timestamps stay UTC. Files end with a
"## Your notes" section; re-running preserves notes (distinct notes
in older and newer copies merge) and replaces older generated copies
of the same transcript only after the new file is written. Existing
files this script did not generate are never overwritten unless
--force is given. Symlinks are never followed, and
archive paths that escape the export are refused. Odd field types and
lone surrogates (legal in JSON) are cleaned rather than crashing the
conversion, and an unwritable output folder is a clean error.
Workspace entries with no usable shape are counted in the summary
instead of vanishing silently. A zip carrying two different files
under one name is refused rather than silently keeping the second,
and a reused turn_id with different content keeps both turns.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import unicodedata
import zipfile
import zlib
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

__version__ = "1.0.6"
MAX_MANIFEST_BYTES = 512 << 20
MAX_FILE_BYTES = 2 << 30
NOTES_HEADING = "## Your notes"
NOTES_MARKER = "<!-- keepsake:notes -->"
GENERATED_MARKER = "<!-- keepsake:generated muse -->"
ARCHIVE_SUBDIR = Path("muse") / "account-0"
WINDOWS_RESERVED = {"con", "prn", "aux", "nul"} | {
    f"{p}{n}" for p in ("com", "lpt") for n in range(1, 10)}
ARCHIVE_ERRORS = (OSError, EOFError, RuntimeError, NotImplementedError,
                  zipfile.BadZipFile, zlib.error)


class ExportError(Exception):
    pass


def safe_member_name(name):
    """Normalize an archive member name, refusing escapes."""
    if not isinstance(name, str) or not name:
        raise ExportError("export contains an unnamed file")
    name = name.replace("\\", "/")
    parts = [p for p in name.split("/") if p not in ("", ".")]
    if name.startswith("/") or ".." in parts or not parts:
        raise ExportError(f"unsafe path in export: {name!r}")
    return "/".join(parts)


def read_entries(source):
    """Return {member_name: bytes} for a zip or folder export."""
    source = Path(source)
    entries = {}

    def add(name, data):
        # A zip may carry two members with one name (or names that
        # collide after normalizing, "./a" vs "a"). Keeping only the
        # second silently replaced a duplicated manifest.json or
        # workspace file; identical copies are harmless, distinct
        # ones are ambiguous, so refuse loudly instead of guessing.
        if name in entries and entries[name] != data:
            raise ExportError(
                f"export contains two different files named {name!r} "
                "— re-download the export and try again")
        entries[name] = data
    if source.is_dir():
        root = source.resolve()
        try:
            for path in sorted(source.rglob("*")):
                if path.is_symlink() or not path.is_file():
                    continue
                if root not in path.resolve().parents:
                    continue
                name = safe_member_name(path.relative_to(source).as_posix())
                if path.stat().st_size > MAX_FILE_BYTES:
                    raise ExportError(f"file too large in export: {name}")
                add(name, path.read_bytes())
        except OSError as exc:
            raise ExportError(f"cannot read export folder: {exc}") from exc
    elif source.is_file():
        try:
            with zipfile.ZipFile(source) as zf:
                for info in zf.infolist():
                    if info.is_dir():
                        continue
                    name = safe_member_name(info.filename)
                    if info.file_size > MAX_FILE_BYTES:
                        raise ExportError(f"file too large in export: {name}")
                    add(name, zf.read(info))
        except ARCHIVE_ERRORS as exc:
            raise ExportError(f"cannot read export zip: {exc}") from exc
    else:
        raise ExportError(f"export not found: {source}")
    return entries


def parse_time(value, label):
    if not isinstance(value, str) or not value:
        raise ExportError(f"manifest {label} is missing")
    text = value.replace("Z", "+00:00")
    try:
        moment = datetime.fromisoformat(text)
    except ValueError as exc:
        raise ExportError(f"manifest {label} is not a timestamp: {value!r}") from exc
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc)


def local_time(moment):
    """Local rendering of a UTC moment; absurd years (1/9999) can
    overflow astimezone(), so fall back to the moment itself
    rather than crashing the conversion."""
    try:
        return moment.astimezone()
    except (OverflowError, OSError, ValueError):
        return moment


def load_manifest(entries):
    raw = entries.get("manifest.json")
    if raw is None:
        raise ExportError(
            "no root manifest.json — is this a Muse agent-data export? "
            "(Settings -> Data controls -> Download your agent data)")
    if len(raw) > MAX_MANIFEST_BYTES:
        raise ExportError("manifest.json is implausibly large")
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ExportError(f"manifest.json is not valid JSON: {exc}") from exc
    if not isinstance(manifest, dict) or not isinstance(manifest.get("turns"), list) \
            or not isinstance(manifest.get("workspace_files"), list):
        raise ExportError("unsupported Muse export manifest shape")
    if not manifest["turns"]:
        raise ExportError("export contains no conversation turns")
    parse_time(manifest.get("exported_at"), "exported_at")
    return manifest


def clean_text(value):
    """Str with lone surrogates replaced; non-strings become "".

    Lone surrogates are legal in JSON (e.g. "\ud800" from a truncated
    emoji) but crash every later UTF-8 encode; one bad turn must not
    lose the whole conversion.
    """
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
    return json.dumps(clean_text(str(value)), ensure_ascii=False)


def group_turns(manifest):
    groups = defaultdict(list)
    seen_ids = {}
    for index, turn in enumerate(manifest["turns"]):
        if not isinstance(turn, dict) or turn.get("role") not in ("user", "assistant") \
                or not isinstance(turn.get("content"), str):
            raise ExportError(f"turn {index} has an unsupported shape")
        turn_id = turn.get("turn_id")
        transcript = turn.get("transcript_file") or "main"
        # Only a real id dedupes, and only an identical turn: absent/
        # null/empty ids are not an identity (treating them as one
        # kept just the first id-less turn), and a reused id with
        # different content/role/time/transcript is a distinct turn
        # that deduping on the id alone silently dropped.
        if isinstance(turn_id, (str, int)) and not isinstance(turn_id, bool) \
                and turn_id != "":
            key = (type(turn_id).__name__, turn_id, turn["role"],
                   turn["content"], str(turn.get("created_at")),
                   clean_text(str(transcript)))
            if key in seen_ids:
                # Same turn listed again (e.g. once per channel):
                # one message, but merge its channels so neither
                # channel name is lost from the frontmatter.
                kept = seen_ids[key]
                merged = []
                for raw in (kept.get("channels"), turn.get("channels")):
                    if isinstance(raw, str):
                        raw = [raw]
                    if isinstance(raw, (list, tuple)):
                        merged += [c for c in raw
                                   if isinstance(c, str) and c not in merged]
                if merged:
                    kept["channels"] = merged
                continue
            turn = dict(turn)
            seen_ids[key] = turn
        groups[clean_text(str(transcript))].append(turn)
    for turns in groups.values():
        turns.sort(key=lambda t: parse_time(t.get("created_at"), "turn created_at"))
    return groups


def render(transcript, turns, exported_at):
    first_user = next((t["content"] for t in turns if t["role"] == "user"), "")
    title = clean_title(first_user, "Muse chat")
    created = parse_time(turns[0].get("created_at"), "turn created_at")
    updated = parse_time(turns[-1].get("created_at"), "turn created_at")
    def turn_channels(turn):
        raw = turn.get("channels")
        if isinstance(raw, str):
            raw = [raw]
        if not isinstance(raw, (list, tuple)):
            return []
        return [clean_text(c) for c in raw if isinstance(c, str)]

    channels = sorted({c for t in turns for c in turn_channels(t) if c})
    digest = hashlib.sha256(transcript.encode()).hexdigest()[:12]
    lines = [
        "---",
        "platform: muse",
        f"conversation_id: {yaml_quote('muse-' + digest)}",
        f"title: {yaml_quote(title)}",
        f"created_at: {created.strftime('%Y-%m-%dT%H:%M:%SZ')}",
        f"updated_at: {updated.strftime('%Y-%m-%dT%H:%M:%SZ')}",
        f"exported_at: {yaml_quote(exported_at)}",
        "tags: [keepsake, keepsake/muse]",
        f"message_count: {len(turns)}",
    ]
    if channels:
        lines.append("channels: [" + ", ".join(yaml_quote(c) for c in channels) + "]")
    lines += ["---", "", f"# {title}", ""]
    for turn in turns:
        when = parse_time(turn.get("created_at"), "turn created_at")
        who = "User" if turn["role"] == "user" else "Assistant"
        # Headings are local time, like the extension/Takeout;
        # frontmatter above stays UTC.
        lines += [f"## Turn · {local_time(when):%Y-%m-%d %H:%M:%S}", "",
                  f"**{who}**", "", clean_text(turn["content"]).strip() or
                  "[Muse message has no exported text]", ""]
    lines += [GENERATED_MARKER, NOTES_MARKER, NOTES_HEADING, ""]
    filename = (f"{local_time(created):%Y-%m-%d} {slug(title)} "
                f"({digest}).md")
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
        if path.exists() and not force:
            existing = path.read_bytes().decode("utf-8", "replace")
            if GENERATED_MARKER not in existing:
                raise ExportError(
                    f"refusing to overwrite a file this script did not "
                    f"generate: {path} (use --force)")
        # Older generated copies of the same transcript (title or
        # filename date may change between runs, e.g. a copy
        # written under UTC rerun in a local timezone). Their notes
        # merge with the current file's — distinct blocks all
        # survive, identical ones once — and they are removed only
        # after the new file is safely written, so a refused or
        # failed write loses nothing.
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
    except OSError as exc:
        raise ExportError(f"cannot write {path}: {exc}") from exc


def _digest(text):
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()[:16]


def _mark(segment, marker):
    """Insert ~<marker> before the extension, capping segment bytes."""
    stem, dot, ext = segment.rpartition(".")
    if not dot or not stem or len(ext) > 10 or not ext.isalnum():
        stem, ext = segment, ""
    suffix = f"~{marker}" + (f".{ext}" if ext else "")
    budget = 200 - len(suffix.encode("utf-8"))
    stem = stem[:200]
    while len(stem.encode("utf-8")) > budget:
        stem = stem[:-1]
    return stem.rstrip(" .") + suffix


def safe_segment(raw):
    # "~" is sanitized away too, so a plain segment can never mimic
    # the ~<hash> marker a lossy segment carries: "a:b.md" and
    # "a?b.md" used to both become a-b.md, aborting the copy (or,
    # under --force, silently keeping only the second file).
    # Trailing dots/spaces are stripped by Windows; a leading dot
    # (".gitignore") is a plain safe name and stays untouched.
    cleaned = re.sub(r'[\x00-\x1f<>:"|?*~]', "-", raw).strip(" ").rstrip(".")
    reserved = cleaned.split(".", 1)[0].strip().casefold() in WINDOWS_RESERVED
    if cleaned == raw and not reserved \
            and len(cleaned.encode("utf-8")) <= 200:
        return cleaned
    return _mark(cleaned or "-", _digest(raw))


def safe_workspace_path(value):
    parts = []
    for part in str(value).replace("\\", "/").split("/"):
        if part in ("", ".", ".."):
            continue
        parts.append(safe_segment(part))
    if not parts:
        # e.g. workspace_path ".." — keep the file under a marked
        # name rather than silently dropping it.
        parts = [_mark("-", _digest(str(value)))]
    return Path(*parts)


def _fold(rel):
    # APFS/NTFS fold case (APFS also NFC/NFD): twins name one file.
    return unicodedata.normalize("NFC", rel.as_posix()).casefold()


def copy_workspace(entries, manifest, out_dir, force, dry_run):
    # Collect and validate everything before writing anything, so a
    # refusal cannot leave a partial workspace copy behind.
    planned = []  # [identity, rel Path, data]
    seen = set()
    skipped = 0
    for item in manifest["workspace_files"]:
        if not isinstance(item, dict):
            skipped += 1
            continue
        bundled = item.get("bundled_file_path")
        if not isinstance(bundled, str) or not bundled:
            # Declared in the manifest but nothing to copy from:
            # counted in the summary, never silent.
            skipped += 1
            continue
        member = safe_member_name(bundled)
        data = entries.get(member)
        if data is None:
            raise ExportError(f"export is missing declared workspace file: {member}")
        declared = item.get("size_bytes")
        if isinstance(declared, int) and declared != len(data):
            raise ExportError(f"workspace file size differs from manifest: {member}")
        identity = clean_text(str(item.get("workspace_path") or member))
        key = (identity, hashlib.sha256(data).hexdigest())
        if key in seen:
            continue
        seen.add(key)
        planned.append([identity, safe_workspace_path(identity), data])
    # Distinct paths that still fold to one target (case/Unicode
    # twins, "a\\b.md" vs "a/b.md", "../a.md" vs "a.md"), and one
    # path declared with distinct content, are kept apart with a
    # marker hashed from the identity (or the content, when the
    # identity itself is the duplicate). Every member of a colliding
    # group is marked, so names do not depend on manifest order.
    groups = defaultdict(list)
    for entry in planned:
        groups[_fold(entry[1])].append(entry)
    for group in groups.values():
        if len(group) < 2:
            continue
        identities = [entry[0] for entry in group]
        for entry in group:
            # A duplicated identity needs a content marker; hashing
            # the identity would mark both copies with the same name.
            marker = hashlib.sha256(entry[2]).hexdigest()[:16] \
                if identities.count(entry[0]) > 1 else _digest(entry[0])
            entry[1] = entry[1].with_name(_mark(entry[1].name, marker))
    # A file that is also another file's directory ("thing" beside
    # "thing/inner.md") cannot exist as both; mark the file.
    ancestors = set()
    for entry in planned:
        parts = _fold(entry[1]).split("/")
        ancestors.update("/".join(parts[:i]) for i in range(1, len(parts)))
    for entry in planned:
        if _fold(entry[1]) in ancestors:
            entry[1] = entry[1].with_name(
                _mark(entry[1].name, _digest(entry[0])))
    targets = [(out_dir / "workspace" / rel, data)
               for _, rel, data in planned]
    if dry_run:
        return len(targets), skipped
    workspace_root = out_dir / "workspace"
    for target, data in targets:
        parent = target.parent
        while parent != workspace_root and workspace_root in parent.parents:
            if parent.exists() and not parent.is_dir():
                raise ExportError(
                    f"workspace folder path is an existing file: {parent}")
            parent = parent.parent
        if target.exists() and not target.is_file():
            raise ExportError(
                f"workspace target is an existing folder: {target}")
        if target.exists() and not force and target.read_bytes() != data:
            raise ExportError(
                f"refusing to overwrite changed workspace file: {target} "
                "(use --force)")
    for target, data in targets:
        try:
            atomic_write(target, data)
        except OSError as exc:
            raise ExportError(
                f"cannot write workspace file {target}: {exc}") from exc
    return len(targets), skipped


def convert(source, output, force=False, dry_run=False):
    entries = read_entries(source)
    manifest = load_manifest(entries)
    groups = group_turns(manifest)
    out_dir = Path(output) / ARCHIVE_SUBDIR
    written = []
    for transcript, turns in sorted(groups.items()):
        filename, text, digest = render(transcript, turns, manifest["exported_at"])
        target = out_dir / filename
        if dry_run:
            written.append(target)
            continue
        # write_generated merges notes from, and only then removes,
        # older generated copies of this transcript.
        write_generated(target, text, force, digest)
        written.append(target)
    copied, skipped = copy_workspace(entries, manifest, out_dir,
                                     force, dry_run)
    return written, copied, skipped


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Convert a Muse agent-data export to Markdown.")
    parser.add_argument("export", help="Muse export .zip or unzipped folder")
    parser.add_argument("output", nargs="?", default="Keepsake",
                        help="base folder (default: Keepsake)")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true",
                        help="overwrite files this script did not generate")
    parser.add_argument("--version", action="version",
                        version=f"muse-to-markdown {__version__}")
    args = parser.parse_args(argv)
    try:
        written, copied, skipped = convert(args.export, args.output,
                                           args.force, args.dry_run)
    except (ExportError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    verb = "would write" if args.dry_run else "wrote"
    summary = (f"{verb} {len(written)} conversation file(s) and "
               f"{copied} workspace file(s) under "
               f"{Path(args.output) / ARCHIVE_SUBDIR}")
    if skipped:
        noun = "entry" if skipped == 1 else "entries"
        summary += (f"; {skipped} workspace {noun} skipped "
                    "(unsupported shape)")
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
