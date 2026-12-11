# Keepsake

Auto-backup your Gemini chats to a Markdown folder on your own computer.
Grok, ChatGPT, and Claude chats back up the same way, each into
its own subfolder; Gemini is the default provider.

This repository hosts the public Keepsake website and the downloadable
extension package only. The extension source code is not published here.

- Website: https://keepsake-backup.github.io/
- Download: https://keepsake-backup.github.io/keepsake.zip
- Install guide: [install-guide.md](install-guide.md)
- Checksum: [keepsake.zip.sha256](keepsake.zip.sha256)
- Version manifest: [version.json](version.json) — installed
  copies check this static file at most once a day to notice new
  versions; it is published together with the ZIP it points at.

## Current package

- Version: 0.3.1
- Packaged: 2026-12-11
- File: `keepsake.zip`
- SHA256: `32b50a37fa7ad90c6c023f4f7589daacf2109d29352bb4fa428abc088dec7453`

This package is the obfuscated build (license gate in WebAssembly).
When a new version ships, the version, date, and checksum above are
updated with it.

Verify a download with:

```sh
shasum -a 256 -c keepsake.zip.sha256
```

Free manual sync of the last 7 days; a $29 founding one-time lifetime license (regular $39) adds
scheduled auto-sync, full-history backfill, and attachment downloads.
No account, no server, no telemetry.

Keepsake follows a "file over app" approach: one plain-text Markdown
file per conversation in a folder you control, readable with Obsidian,
any editor, grep, git, or your own tools — including if Keepsake
itself goes away. No Keepsake database, account, or export step.

Support: slippery@muse.ai. Refund policy (14 days, manual crypto
refund) is in the [FAQ](https://keepsake-backup.github.io/faq.html).

Keepsake is not affiliated with, endorsed by, or sponsored by Google.
Gemini is a trademark of Google LLC.
