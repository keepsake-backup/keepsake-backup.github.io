<!-- Canonical: https://keepsake-backup.github.io/gemini-chats-in-obsidian.html | Markdown twin generated from the HTML page; do not edit by hand. -->

[Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)
[Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html)
[FAQ](https://keepsake-backup.github.io/faq.html)
[Privacy](https://keepsake-backup.github.io/privacy.html)

# Gemini chats in Obsidian

If your notes live in Obsidian, your AI chats probably should too — searchable next to everything else, in the same plain-Markdown system, under your control. Keepsake writes each Gemini conversation as a `.md` file into a folder you choose. Choose a folder inside your vault, and your Gemini history becomes part of the vault, kept current automatically.

## The workflow

- Create a folder in your vault for the archive — `Keepsake` (or `AI Chats/Keepsake`). Keeping it in its own folder keeps generated files separate from notes you write by hand, and makes it easy to exclude from anything you do not want them in.

- Download the free ZIP and Load-unpacked it in Chrome, Edge, Brave, or Arc (Developer mode on the extensions page), sign in to Gemini in that profile, click the Keepsake icon, and choose that vault folder. The free plan syncs the last 7 days manually, so you can see exactly what the files look like in Obsidian before paying.

- On the paid plan ($29 founding one-time lifetime license, regular $39), choose *Full sync once, then since last sync* to backfill your whole history, and set auto-sync to hourly — scheduled runs cover every account you have synced or included, one at a time, not just the one on screen. From then on, new conversations appear in the vault on their own, and resumed old conversations are refetched and updated in place.

That is the whole integration. There is no plugin to configure and no sync service in the middle: Keepsake writes files, Obsidian reads files, and whatever you already use to sync your vault (Obsidian Sync, iCloud, Dropbox, git) carries the archive along like any other note.

## What the files look like

One file per conversation, with stable filenames, the conversation title up front, and turns in readable Markdown with local-time headings — shaped to sit comfortably beside a Google Takeout archive if you keep one (see [Takeout, explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html)). Because the files are plain Markdown, everything you already do works: Obsidian search, backlinks from your own notes into a chat, grep from the terminal, feeding the folder to your own scripts or local tools.

```
AI Chats/Gemini/
  2026-…-conversation-title.md
  2026-…-another-conversation.md
  projects/
    Field notes (nb-…)/   ← Gemini notebook chats + _project.md
  _attachments/
    image-from-a-chat.png
```

Gemini notebook chats and chats with your own Gems archive into those `projects/<Name> (<id>)/` folders with a `_project.md` bundle of description, instructions where exposed, and source-file names — new in 0.4.0 and not yet live-proven against real accounts, and ChatGPT/Claude project-file originals download where exposed, Gemini/Grok knowledge files are names only (for Gems, see the [rescue guide](https://keepsake-backup.github.io/gemini-gems-rescue.html) — personal accounts December 17, 2026, Workspace March and June 2027).

On the paid plan, attachments and generated media are downloaded into `_attachments/` and linked locally (images inline), so a chat that produced an image still shows it in Obsidian years later, with no dependence on a Google URL. On the free plan, attachments are remote links, which can expire — fine for trying the workflow, not for an archive. Details in the [FAQ](https://keepsake-backup.github.io/faq.html).

## Practical notes

- **Volume:** a full-history backfill can mean hundreds or thousands of files. That is normal for a vault, but the dedicated folder matters — it keeps your file explorer and graph view usable, and lets you scope searches.

- **Your notes survive updates:** when a conversation gains new turns, Keepsake rewrites the generated part of its file — but every file ends with a **Your notes** section below a divider, and anything you write there is kept verbatim across resyncs, including title renames. Annotate there, or in a separate note that links to the chat; edits above the divider are the part a resync replaces.

- **Folder permission:** Chrome may occasionally ask you to re-confirm access to the folder. Captures that could not be written wait inside the extension until you re-grant it; nothing is lost and nothing downloads itself. See the [FAQ](https://keepsake-backup.github.io/faq.html).

- **Privacy:** no account, no server, no telemetry. Keepsake reads through your signed-in Gemini session and writes only to your folder. The [privacy policy](https://keepsake-backup.github.io/privacy.html) is short because there is little to disclose.

## Why not a multi-service archive tool?

Tools that archive ChatGPT, Claude, and Gemini together, with their own search and desktop apps, are a reasonable choice if you want that system. Keepsake covers Gemini, Grok, ChatGPT, and Claude, each archiving into their own subfolder of the same vault folder, from their account cards on the setup page — but deliberately stops there: no Keepsake search app or database, just files in your vault, set-and-forget. If your vault is the system, that narrowness is the feature. The broader comparison is in [How to back up your Gemini chat history](https://keepsake-backup.github.io/backup-gemini-chat-history.html) and [Export Gemini chats to Markdown](https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html).

[Download Keepsake for Chrome — free](https://github.com/keepsake-backup/keepsake-backup.github.io/releases/download/v0.5.81/keepsake-v0.5.81.zip) [Get a founding lifetime license — $29 by card or crypto, then $39](https://www.getly.store/product/keepsake-lifetime-license)

Direct download, no browser store: unzip, turn on Developer mode in Chrome, Edge, Brave, or Arc, and Load unpacked. Free version first; the paid license key unlocks the same install.

Free manual 7-day sync first; the license unlocks auto-sync of every configured account, full-history backfill, and attachment downloads, verified offline. One honest caveat, as everywhere on this site: Keepsake uses Gemini's internal web API, which Google can change. The files already in your vault are yours regardless.

[Home](https://keepsake-backup.github.io/index.html) · [Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html) · [Export to Markdown](https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html) · [Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html) · [Takeout explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html) · [Set it up for a parent](https://keepsake-backup.github.io/set-it-up-for-a-parent.html) · [FAQ](https://keepsake-backup.github.io/faq.html) · [Privacy](https://keepsake-backup.github.io/privacy.html)

Keepsake is an independent tool for backing up your own AI chats. It is not affiliated with, endorsed by, or sponsored by Google. Gemini is a trademark of Google LLC. Obsidian is a trademark of its respective owner; Keepsake is not affiliated with Obsidian either.
