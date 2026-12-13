<!-- Canonical: https://keepsake-backup.github.io/claude-export.html | Markdown twin generated from the HTML page; do not edit by hand. -->

[Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)[Free route](https://keepsake-backup.github.io/free-backup-guide.html)[FAQ](https://keepsake-backup.github.io/faq.html)[Privacy](https://keepsake-backup.github.io/privacy.html)

# Claude export, and a backup that stays current

Claude's official export (Settings → Privacy → Export data, web or Desktop) sends a download link valid for 24 hours. It omits uploaded-file contents, artifacts come as links, and Team/Enterprise exports are owner-gated. It is a one-off snapshot in JSON, not a living archive.

## The snapshot problem

Official exports are the right free starting point — use them for your old history. But a snapshot starts going stale the moment it is made, and the format is built for machines, not for reading in Obsidian or any text editor years later.

## What Keepsake adds

Keepsake writes Claude conversations as Markdown files in your folder from your signed-in session, each provider in its own subfolder. Free syncs the last 7 days manually; paid adds scheduled auto-sync of every configured account and full-history backfill. Claude project chats archive into `projects/<Name> (<id>)/` folders with a `_project.md` bundle (new in 0.4.0, not yet live-proven; ChatGPT/Claude project-file originals download where exposed, Gemini/Grok knowledge files are names only), and your own notes at the end of a conversation file survive resyncs. On the paid plan, Claude workspace files and project documents/PDFs download where Claude exposes them; other Claude attachment metadata stays linked, with extracted text kept in the Markdown.

Gemini, Grok, ChatGPT, and Claude in one extension, each provider into its own subfolder. Free manual sync of the last 7 days; paid ($29 founding lifetime, regular $39) adds scheduled auto-sync of every configured account while Chrome is open, full-history backfill, and attachment downloads into `_attachments/` (Claude workspace/project files download where Claude exposes them; other Claude attachment metadata stays linked). Project chats (Claude, ChatGPT, Grok), Gemini notebook chats, and chats with your own Gems archive into `projects/<Name> (<id>)/` folders with a `_project.md` bundle — new in 0.4.0 and not yet live-proven against real accounts, and ChatGPT/Claude project-file originals download where exposed, Gemini/Grok knowledge files are names only — and a **Your notes** section at the end of each conversation file is kept verbatim across resyncs. Plain Markdown files written directly to a folder you choose. No account, no server, no telemetry; license verified offline. Distributed as a direct ZIP (Developer mode + Load unpacked), paid checkout opening soon (card or crypto planned) — that install friction and the wait are Keepsake's honest downside, along with being new: Gemini is live-proven, the other providers are newer.

## The free route, whoever you pick

You may not need to pay anyone. Official exports cover your old history, our [free converter script](https://keepsake-backup.github.io/takeout-to-markdown.py) turns a Gemini Takeout into Markdown, and free Keepsake syncs the last 7 days when you click Sync. Step by step for all four providers: [Back up your AI chats for free](https://keepsake-backup.github.io/free-backup-guide.html).

[Download Keepsake for Chrome — free](https://github.com/keepsake-backup/keepsake-backup.github.io/releases/download/v0.5.12/keepsake-v0.5.12.zip) [See how Keepsake works](https://keepsake-backup.github.io/index.html) [Get a founding lifetime license — $29, then $39 (checkout opening soon)](https://keepsake-backup.github.io/faq.html#paying)

Related: [Google Takeout Gemini export, explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html) · [Back up your AI chats for free](https://keepsake-backup.github.io/free-backup-guide.html) · [Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)

[Home](https://keepsake-backup.github.io/index.html) · [Free backup guide](https://keepsake-backup.github.io/free-backup-guide.html) · [FAQ](https://keepsake-backup.github.io/faq.html) · [Privacy](https://keepsake-backup.github.io/privacy.html) · [License terms](https://keepsake-backup.github.io/terms.html)

Keepsake is an independent tool for backing up your own chats. It is not affiliated with, endorsed by, or sponsored by Google, xAI, OpenAI, or Anthropic, or by any product compared on this page. Product names belong to their owners. Comparison checked December 11, 2026 against public vendor pages; features and prices change — check before buying.
