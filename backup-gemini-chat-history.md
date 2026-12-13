<!-- Canonical: https://keepsake-backup.github.io/backup-gemini-chat-history.html | Markdown twin generated from the HTML page; do not edit by hand. -->

[Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)
[Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html)
[FAQ](https://keepsake-backup.github.io/faq.html)
[Privacy](https://keepsake-backup.github.io/privacy.html)

# How to back up your Gemini chat history

If you have months or years of Gemini conversations, you have probably noticed the uncomfortable part: there is no real backup. Your history lives in your Google account, on Google's terms, and the ways to get it out were not designed to keep a copy current. This page walks through the options honestly — including the ones that are not Keepsake.

## Why a backup, at all?

Chat history quietly becomes a work archive: drafts, research threads, code you iterated on, decisions you reasoned through. It can disappear or become unreachable in ordinary ways — an account problem, an accidental deletion, a workspace change, a retention policy you did not know about. A local copy in plain files is insurance that does not depend on any of that. It is also searchable with tools you already have, and it can sit next to the rest of your notes.

## Option 1: Google Takeout

Takeout is Google's data-export service: you request an archive, wait, and download a bundle. For Gemini activity it is a snapshot of the moment you asked — useful as a one-time dump, not as a backup. Nothing keeps it current; next month's chats require another manual request, another wait, another bundle to file away and reconcile with the last one. The format is also oriented toward records of activity rather than a readable folder of conversations. We go into detail in [Google Takeout Gemini export, explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html).

Verdict: fine as an occasional snapshot. Not a backup routine anyone will actually keep up.

## Option 2: One-click chat exporters

Browser extensions that export the conversation you are looking at — to Markdown, PDF, or a shareable page — are good at their job: saving or sharing one chat. They are the wrong shape for history backup. Backing up hundreds of conversations means opening and exporting each one, and keeping the archive current means remembering to do it for every new chat, forever. A backup that depends on remembering is not a backup. If one-chat export is what you need, see [Export Gemini chats to Markdown](https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html) for how the formats compare.

## Option 3: Copy and paste, or screenshots

Works for one paragraph. Does not scale, loses structure, and attachments become a separate scavenger hunt. Mentioned only so the list is complete.

## Option 4: Automatic backup to a folder you own

This is what [Keepsake](https://keepsake-backup.github.io/index.html) does, and it is the only shape that solves the actual problem:

- **Complete once:** backfill your full history — every conversation still in your account — as one Markdown file per conversation.

- **Current without you:** scheduled auto-sync covers every account you have synced or included, one at a time, and fetches only new or updated conversations, including old chats you resume later.

- **Yours:** plain `.md` files in a folder you choose (Dropbox, iCloud Drive, Documents, an Obsidian vault). No account, no server, no telemetry; your chats never leave your machine.

- **Attachments included** on the paid plan, downloaded into an `_attachments/` folder and linked locally, so the archive does not depend on Google URLs that can expire.

- **Notebooks, Gems, and your notes:** Gemini notebook chats and chats with your own Gems archive into `projects/<Name> (<id>)/` folders with a `_project.md` bundle (new in 0.4.0, not yet live-proven; ChatGPT/Claude project-file originals download where exposed, Gemini/Grok knowledge files are names only), and a **Your notes** section at the end of each conversation file is kept verbatim across resyncs.

|  | Takeout | One-click exporter | Keepsake |
| --- | --- | --- | --- |
| Whole history | Snapshot, by hand | One chat at a time | Full backfill (paid) |
| Stays current | No | Only if you remember | Auto-sync while Chrome is open (paid) |
| Format | Activity records | Per-chat file | Markdown folder, one file per chat |
| Attachments | Varies | Varies | Downloaded locally (paid) |

## Setting it up

- Download the free ZIP, unzip it somewhere permanent, then in Chrome, Edge, Brave, or Arc turn on Developer mode on the extensions page and click **Load unpacked**. Pin Keepsake to the toolbar. The free plan syncs manually, covering the last 7 days — enough to see your real chats land in your folder before paying anything.

- Sign in to Gemini in that Chrome profile, click the Keepsake icon, choose your archive folder, and click **Sync**.

- For the full backup, get the $29 founding one-time lifetime license (regular $39), paste the key in the popup's *Plan* row (or the setup page's *Plan* step), choose *Full sync once, then since last sync*, and set auto-sync to hourly. The first run can take a while if you have thousands of chats; after that, runs only fetch what changed.

[Download Keepsake for Chrome — free](https://github.com/keepsake-backup/keepsake-backup.github.io/releases/download/v0.5.22/keepsake-v0.5.22.zip) [Get a founding lifetime license — $29 by card or crypto, then $39](https://www.getly.store/product/keepsake-lifetime-license)

Direct download, no browser store: unzip, turn on Developer mode in Chrome, Edge, Brave, or Arc, and Load unpacked. Free version first; the paid license key unlocks the same install.

Keeping your notes in Obsidian? The archive folder can live inside your vault: [Gemini chats in Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html). Setting this up for a family member instead? [Set it up for a parent](https://keepsake-backup.github.io/set-it-up-for-a-parent.html).

## The honest caveat

Keepsake reads your chats through Gemini's internal web API, which Google can change at any time. No tool in this category can promise permanence, and you should be suspicious of one that does. What a local archive does guarantee is the other direction: everything already backed up stays backed up, as plain files you can read without Keepsake, without Chrome, and without your Google account. A breakage costs recency, not history. See the [FAQ](https://keepsake-backup.github.io/faq.html) for what happens when things go sideways, and the [privacy policy](https://keepsake-backup.github.io/privacy.html) for exactly what the extension touches.

[Home](https://keepsake-backup.github.io/index.html) · [Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html) · [Export to Markdown](https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html) · [Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html) · [Takeout explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html) · [Set it up for a parent](https://keepsake-backup.github.io/set-it-up-for-a-parent.html) · [FAQ](https://keepsake-backup.github.io/faq.html) · [Privacy](https://keepsake-backup.github.io/privacy.html)

Keepsake is an independent tool for backing up your own AI chats. It is not affiliated with, endorsed by, or sponsored by Google. Gemini is a trademark of Google LLC.
