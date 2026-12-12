<!-- Canonical: https://keepsake-backup.github.io/chatgpt-export.html | Markdown twin generated from the HTML page; do not edit by hand. -->

[Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)[Free route](https://keepsake-backup.github.io/free-backup-guide.html)[FAQ](https://keepsake-backup.github.io/faq.html)[Privacy](https://keepsake-backup.github.io/privacy.html)

# ChatGPT export, and a backup that stays current

ChatGPT's official export (Settings → Data controls → Export data) emails you a download link — it can take up to 7 days and the link expires after 24 hours. You get a ZIP of JSON, not readable Markdown, and it is a snapshot: new chats are not in it, and you must remember to request it again.

## The snapshot problem

Official exports are the right free starting point — use them for your old history. But a snapshot starts going stale the moment it is made, and the format is built for machines, not for reading in Obsidian or any text editor years later.

## What Keepsake adds

Keepsake reads your signed-in ChatGPT session in your browser and writes each conversation as a Markdown file in your folder, attachments downloaded on the paid plan. Free syncs the last 7 days by hand; paid auto-syncs every configured account on a schedule and backfills full history. ChatGPT project chats archive into `projects/<Name> (<id>)/` folders with a `_project.md` bundle (new in 0.4.0, not yet live-proven; ChatGPT/Claude project-file originals download where exposed, Gemini/Grok knowledge files are names only), and your own notes at the end of a conversation file survive resyncs.

Gemini, Grok, ChatGPT, and Claude in one extension, each provider into its own subfolder. Free manual sync of the last 7 days; paid ($29 founding lifetime, regular $39) adds scheduled auto-sync of every configured account while Chrome is open, full-history backfill, and attachment downloads into `_attachments/` (Claude workspace/project files download where Claude exposes them; other Claude attachment metadata stays linked). Project chats (Claude, ChatGPT, Grok), Gemini notebook chats, and chats with your own Gems archive into `projects/<Name> (<id>)/` folders with a `_project.md` bundle — new in 0.4.0 and not yet live-proven against real accounts, and ChatGPT/Claude project-file originals download where exposed, Gemini/Grok knowledge files are names only — and a **Your notes** section at the end of each conversation file is kept verbatim across resyncs. Plain Markdown files written directly to a folder you choose. No account, no server, no telemetry; license verified offline. Distributed as a direct ZIP (Developer mode + Load unpacked), paid checkout opening soon (card or crypto planned) — that install friction and the wait are Keepsake's honest downside, along with being new: Gemini is live-proven, the other providers are newer.

## The free route, whoever you pick

You may not need to pay anyone. Official exports cover your old history, our [free converter script](https://keepsake-backup.github.io/takeout-to-markdown.py) turns a Gemini Takeout into Markdown, and free Keepsake syncs the last 7 days when you click Sync. Step by step for all four providers: [Back up your AI chats for free](https://keepsake-backup.github.io/free-backup-guide.html).

[Download Keepsake for Chrome — free](https://github.com/keepsake-backup/keepsake-backup.github.io/releases/download/v0.5.11/keepsake-v0.5.11.zip) [See how Keepsake works](https://keepsake-backup.github.io/index.html) [Get a founding lifetime license — $29, then $39 (checkout opening soon)](https://keepsake-backup.github.io/faq.html#paying)

Related: [Google Takeout Gemini export, explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html) · [Back up your AI chats for free](https://keepsake-backup.github.io/free-backup-guide.html) · [Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)

[Home](https://keepsake-backup.github.io/index.html) · [Free backup guide](https://keepsake-backup.github.io/free-backup-guide.html) · [FAQ](https://keepsake-backup.github.io/faq.html) · [Privacy](https://keepsake-backup.github.io/privacy.html) · [License terms](https://keepsake-backup.github.io/terms.html)

Keepsake is an independent tool for backing up your own chats. It is not affiliated with, endorsed by, or sponsored by Google, xAI, OpenAI, or Anthropic, or by any product compared on this page. Product names belong to their owners. Comparison checked December 11, 2026 against public vendor pages; features and prices change — check before buying.
