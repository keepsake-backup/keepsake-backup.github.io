# Keepsake

Auto-backup your Gemini chats to a Markdown folder on your own computer.

This repository hosts the public Keepsake website and the downloadable
extension package only. The extension source code is not published here.

- Website: https://geodeo42.github.io/keepsake-site/
- Download: https://geodeo42.github.io/keepsake-site/keepsake.zip
- Install guide: [install-guide.md](install-guide.md)
- Checksum: [keepsake.zip.sha256](keepsake.zip.sha256)
- Version manifest: [version.json](version.json) — installed
  copies check this static file at most once a day to notice new
  versions; it is published together with the ZIP it points at.

## Current package

- Version: 0.2.0
- Packaged: 2026-12-11
- File: `keepsake.zip`
- SHA256: `ca5fd281a0967004fbbf696985116f1619ac6ca69804b212babd66c57903fc9b`

This package is the obfuscated build (license gate in WebAssembly).
When a new version ships, the version, date, and checksum above are
updated with it.

Verify a download with:

```sh
shasum -a 256 -c keepsake.zip.sha256
```

Free manual sync of the last 7 days; a $29 one-time lifetime license adds
scheduled auto-sync, full-history backfill, and attachment downloads.
No account, no server, no telemetry.

Support: slippery@muse.ai. Refund policy (14 days, manual crypto
refund) is in the [FAQ](https://geodeo42.github.io/keepsake-site/faq.html).

Keepsake is not affiliated with, endorsed by, or sponsored by Google.
Gemini is a trademark of Google LLC.
