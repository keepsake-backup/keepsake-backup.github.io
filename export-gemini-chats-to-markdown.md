<!-- Canonical: https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html | Markdown twin generated from the HTML page; do not edit by hand. -->

**[Keepsake](https://keepsake-backup.github.io/index.html)**

[Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)
[Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html)
[FAQ](https://keepsake-backup.github.io/faq.html)
[Privacy](https://keepsake-backup.github.io/privacy.html)

# Export Gemini chats to Markdown

"Export to Markdown" can mean two different jobs, and picking the right tool depends on which one you have: saving the one conversation in front of you, or getting your whole Gemini history into Markdown files you own. This page covers both.

## Job 1: Export the chat you are looking at

If you want to share a conversation, paste it into a document, or archive one important thread, a one-click exporter extension is the right shape: open the chat, click, get a `.md` file (or PDF, or a shareable page). Keepsake is not built for this and will not pretend otherwise — it has no share links and no per-chat export button, because its job is the other one.

## Job 2: Export your whole history, and keep it exported

If what you actually want is "all of my Gemini chats, as Markdown, on my computer, and still true next month," one-click export breaks down: hundreds of chats to open one by one, and every new conversation needs remembering. That is the job [Keepsake](https://keepsake-backup.github.io/index.html) does:

- Every conversation becomes one Markdown file in a folder you choose — Dropbox, iCloud Drive, Documents, or inside an [Obsidian vault](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html).

- Free plan: manual sync covering the last 7 days, attachments linked to their Google URLs. Enough to verify the format on your real chats.

- Paid plan ($29 founding one-time lifetime license, regular $39): full-history backfill, scheduled auto-sync while Chrome is open, and attachments downloaded into `_attachments/` and linked locally.

- Later syncs only fetch new or updated conversations — including old chats you resume — so the folder stays current without re-exporting everything. Scheduled auto-sync covers every account you have synced or included, not just the one on screen.

- Gemini notebook chats and chats with your own Gems archive into `projects/ ()/` folders with a `_project.md` bundle — new in 0.4.0, not yet live-proven, knowledge-file originals not downloaded yet. And a **Your notes** section at the end of each file is kept verbatim when a resync rewrites the conversation above it.

- No account, no server, no telemetry. Your chats are read through your signed-in Gemini session and written only to your folder. License keys verify offline.

|  | One-click exporter | Keepsake |
| --- | --- | --- |
| Unit of export | The open conversation | Your whole history, then incremental |
| Keeping it current | You remember, every time | Auto-sync on a schedule (paid) |
| Best for | Sharing, one-off saves | Backup, searchable archive, notes system |
| Output | Single file per click | Markdown folder, one file per chat |

## What the Markdown looks like

Plain, readable Markdown: the conversation title up front, your turns and Gemini's turns as headed sections with local times, code blocks and lists preserved as Markdown rather than flattened text, and stable filenames so re-syncs update the same file instead of piling up copies, and a **Your notes** section at the end that resyncs preserve verbatim. The convention is shaped to sit beside a Google Takeout archive if you keep one — see [Google Takeout Gemini export, explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html). Because it is just text files, the archive is greppable, diffable, and readable with no special software, including if Keepsake itself goes away.

## Getting started

- Download the free ZIP, unzip it somewhere permanent, then in Chrome, Edge, Brave, or Arc turn on Developer mode on the extensions page and click **Load unpacked**. Pin Keepsake to the toolbar.

- Sign in to Gemini in that Chrome profile, click the Keepsake icon, choose your folder, and click **Sync**. The free 7-day sync shows you the format immediately.

- To export everything and stop thinking about it, add the lifetime license, choose *Full sync once, then since last sync*, and set auto-sync to hourly.

[Download free ZIP](https://github.com/keepsake-backup/keepsake-backup.github.io/releases/download/v0.5.5/keepsake-0.5.5-chrome.zip) [Get a founding lifetime license — $29, then $39 (checkout opening soon)](https://keepsake-backup.github.io/faq.html#paying)

Direct download, no browser store: unzip, turn on Developer mode in Chrome, Edge, Brave, or Arc, and Load unpacked. Free version first; the paid license key unlocks the same install.

One honest caveat: Keepsake reads chats through Gemini's internal web API, which Google can change at any time. Already-exported files are plain Markdown in your folder and survive any breakage; see the [FAQ](https://keepsake-backup.github.io/faq.html). For the wider backup picture, read [How to back up your Gemini chat history](https://keepsake-backup.github.io/backup-gemini-chat-history.html).

[Home](https://keepsake-backup.github.io/index.html) · [Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html) · [Export to Markdown](https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html) · [Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html) · [Takeout explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html) · [Set it up for a parent](https://keepsake-backup.github.io/set-it-up-for-a-parent.html) · [FAQ](https://keepsake-backup.github.io/faq.html) · [Privacy](https://keepsake-backup.github.io/privacy.html)

Keepsake is an independent tool for backing up your own Gemini chats. It is not affiliated with, endorsed by, or sponsored by Google. Gemini is a trademark of Google LLC.
