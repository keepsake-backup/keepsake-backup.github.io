<!-- Canonical: https://keepsake-backup.github.io/google-takeout-gemini-export.html | Markdown twin generated from the HTML page; do not edit by hand. -->

**[Keepsake](https://keepsake-backup.github.io/index.html)**

[Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)
[Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html)
[FAQ](https://keepsake-backup.github.io/faq.html)
[Privacy](https://keepsake-backup.github.io/privacy.html)

# Google Takeout Gemini export, explained

When people look for a way to download their Gemini chat history, Google Takeout is usually the first answer they find — it is Google's official data-export service, after all. It is worth understanding what it does and does not give you, because the gap between "export" and "backup" is exactly where chat history gets lost.

## What Takeout is

Takeout lets you request a copy of data from Google services. You pick the services, choose a format and delivery method, wait for Google to prepare the archive, then download a bundle (often several large ZIP files). For Gemini, the relevant data comes through your Gemini / My Activity records. It is a legitimate, official way to get a copy of your data out, and for a one-time snapshot — leaving an account, say — it may be all you need.

## What Takeout is not

- **Not a backup.** A Takeout archive is frozen at the moment you requested it. Tomorrow's conversations are not in it, and nothing updates it. Staying backed up means repeating the whole request-wait-download-file routine on a schedule you maintain yourself, then reconciling overlapping bundles.

- **Not a readable chat archive.** The export is oriented toward activity records, not a folder of conversations you can open, search, and link from your notes. Turning it into readable per-conversation documents is a conversion project, and you would redo it after every new export.

- **Not immediate.** Archives take time to prepare, and large ones arrive split across multiple files. That is fine for an annual snapshot and wrong for "I need a copy before something changes."

- **Not clearly complete for attachments.** Media you uploaded or generated may not come back in a form that sits naturally beside the conversation text that references it.

None of this is a criticism of Takeout; it was built for data portability, not for keeping a living archive. The problem is only that it is often the *only* option people find.

## How Keepsake differs

[Keepsake](https://keepsake-backup.github.io/index.html) is built for the living-archive job:

|  | Google Takeout | Keepsake |
| --- | --- | --- |
| Trigger | You request, wait, download | Auto-sync of every configured account on a schedule while Chrome is open (paid) |
| Freshness | Snapshot of request day | Kept current; only new/updated chats fetched |
| Format | Activity-record bundle | One readable Markdown file per conversation |
| Attachments | Not beside the text | Downloaded to _attachments/, linked locally (paid) |
| Where it lives | Downloaded bundle you file away | A folder you choose, e.g. Dropbox or an Obsidian vault |

Keepsake's file conventions are deliberately Takeout-shaped, so the two sit beside each other cleanly: keep your existing Takeout snapshot untouched as the historical record, and let Keepsake maintain the current, readable archive next to it. The free plan syncs the last 7 days manually so you can compare formats on your own chats; the $29 founding one-time lifetime license (regular $39) adds full-history backfill, auto-sync of every configured account, and attachment downloads. Notebook/Gem chats archive into `projects/` folders (new in 0.4.0, not yet live-proven) and your own notes in a file survive resyncs. No account, no server, no telemetry; keys verify offline.

## The free route, step by step

Takeout for history, our free [converter script](https://keepsake-backup.github.io/takeout-to-markdown.py) for Markdown, free Keepsake weekly for new chats: [Back up your AI chats for free](https://keepsake-backup.github.io/free-backup-guide.html).

## Which should you use?

Use Takeout if you want an occasional official snapshot, or you are closing an account and want everything Google will hand over, once. Use Keepsake if you want your Gemini history backed up continuously as files you can actually read and search — the difference between an export and a backup. Plenty of people reasonably do both: Takeout once a year, Keepsake every hour. For the full comparison, including one-click exporters, see [How to back up your Gemini chat history](https://keepsake-backup.github.io/backup-gemini-chat-history.html) and [Export Gemini chats to Markdown](https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html).

[Download free ZIP](https://github.com/keepsake-backup/keepsake-backup.github.io/releases/download/v0.5.5/keepsake-0.5.5-chrome.zip) [Get a founding lifetime license — $29, then $39 (checkout opening soon)](https://keepsake-backup.github.io/faq.html#paying)

Direct download, no browser store: unzip, turn on Developer mode in Chrome, Edge, Brave, or Arc, and Load unpacked. Free version first; the paid license key unlocks the same install.

The honest caveat applies here too: Keepsake reads through Gemini's internal web API, which Google can change. Files already saved are plain Markdown in your folder either way. See the [FAQ](https://keepsake-backup.github.io/faq.html) and [privacy policy](https://keepsake-backup.github.io/privacy.html).

[Home](https://keepsake-backup.github.io/index.html) · [Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html) · [Export to Markdown](https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html) · [Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html) · [Takeout explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html) · [Set it up for a parent](https://keepsake-backup.github.io/set-it-up-for-a-parent.html) · [FAQ](https://keepsake-backup.github.io/faq.html) · [Privacy](https://keepsake-backup.github.io/privacy.html)

Keepsake is an independent tool for backing up your own Gemini chats. It is not affiliated with, endorsed by, or sponsored by Google. Gemini and Google Takeout are trademarks of Google LLC.
