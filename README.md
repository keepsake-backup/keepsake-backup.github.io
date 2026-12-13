# Keepsake

Back up Gemini, Grok, ChatGPT, and Claude chats as Markdown
files on your own computer, in one base folder.

This repository hosts the public Keepsake website and the downloadable
extension package only. The extension source code is not published here.

- Website: https://keepsake-backup.github.io/
- Download: https://keepsake-backup.github.io/keepsake-v0.5.17.zip
- Install guide: [install-guide.md](install-guide.md)
- Checksum: [keepsake-v0.5.17.zip.sha256](keepsake-v0.5.17.zip.sha256)
- Version manifest: [version.json](version.json) — installed
  copies check this static file at most once a day to notice new
  versions; it is published together with the ZIP it points at.

## Current package

- Version: 0.5.17
- Packaged: 2026-12-13
- File: `keepsake-v0.5.17.zip`
- SHA256: `7fff781ee4b784a2fd1ff7ef9dedf4229aab83c26526660ffd8cbeaf77776960`

This package is the obfuscated build (license gate in WebAssembly).
When a new version ships, the version, date, and checksum above are
updated with it.

Verify a download with:

```sh
shasum -a 256 -c keepsake-v0.5.17.zip.sha256
```

Free manual sync of the last 7 days; a $29 founding one-time lifetime license (regular $39) adds
scheduled auto-sync of every configured account, full-history backfill, and attachment downloads.
Project/notebook/Gem chats archive into `projects/<Name> (<id>)/` folders with `_project.md`
bundles (new in 0.4.0, endpoints not yet live-proven — see the FAQ), and notes you write below
the divider in a conversation file survive resyncs. One base folder holds every provider and
account, laid out by a customizable subfolder pattern (`{provider}/{account}/{project}` by
default, which keeps the previous layout exactly); changing the pattern never moves existing
files until they next save. New in 0.5.4–0.5.6: every sync writes an archive manifest with
per-file SHA-256 checksums plus an `_index.md`, "Verify archive" recomputes checksums and
reports missing/corrupt/extra files, and each archive keeps an `_account.md` snapshot of
provider memory/custom instructions where the provider exposes them.
No account, no server, no telemetry.

Keepsake follows a "file over app" approach: one plain-text Markdown
file per conversation in a folder you control, readable with Obsidian,
any editor, grep, git, or your own tools — including if Keepsake
itself goes away. No Keepsake database, account, or export step.

Checkout for the paid license is live via
[Getly](https://www.getly.store/product/keepsake-lifetime-license)
(card or crypto) — the free download works today too.
Support: slippery@muse.ai. Refund policy (30 days; card refunds to
the original payment method where the processor allows it, crypto
refunds manual) is in the [FAQ](https://keepsake-backup.github.io/faq.html).

Keepsake is not affiliated with, endorsed by, or sponsored by Google.
Gemini is a trademark of Google LLC.
