<!-- Canonical: https://keepsake-backup.github.io/free-backup-guide.html | Markdown twin generated from the HTML page; do not edit by hand. -->

[Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)
[Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html)
[FAQ](https://keepsake-backup.github.io/faq.html)
[Privacy](https://keepsake-backup.github.io/privacy.html)

# Back up your AI chats for free

Honestly? You can get everything that matters without paying us. Official exports cover your old history, free Keepsake keeps recent chats synced if you click Sync now and then, and the paid license is just convenience: scheduled auto-sync of every configured account, full-history backfill inside Keepsake, and attachment downloads. No hostage situation.

## Gemini: Takeout for history + free Keepsake for new chats

- Go to [takeout.google.com](https://takeout.google.com), signed in to the Google account you use for Gemini. Click **Deselect all**.

- Tick **My Activity**, click **All activity data included**, deselect all in the pop-up, tick only **Gemini Apps**, click OK. (The separate “Gemini” entry is Gems/Scheduled Actions, not chats.)

- Optional but recommended: **Multiple formats** → change Activity records from HTML to **JSON**. HTML works too; JSON groups and converts more reliably.

- **Next step** → delivery by email link (or Drive/Dropbox/etc.), **Export once**, **.zip**, largest file size → **Create export**. Google emails you when it is ready; it can take a while.

- Unzip. Your chats are in `Takeout/My Activity/Gemini Apps/MyActivity.json` (or `.html`), with uploaded/generated files beside it.

- Convert to readable Markdown with our free script: [takeout-to-markdown.py](https://keepsake-backup.github.io/takeout-to-markdown.py) (Python 3, standard library only, runs locally). `python3 takeout-to-markdown.py takeout.zip "AI chats archive" --account-email you@example.com` (your Google account email) writes into `AI chats archive/gemini/you@example.com/` — the same account folder Keepsake itself syncs that account into, so converted history and live syncs sit side by side. Without `--account-email` the script writes to `gemini/account-0/` instead, which is *not* the folder Keepsake syncs into when it can see your email.

- Install free Keepsake and point it at the same `AI chats archive` archive folder (never the extension folder you loaded Keepsake from — they must not be the same folder). Click **Sync** regularly — free covers the last 7 days, so a weekly click keeps you current.

**Honest limits:** Takeout is an activity log, not tidy conversations — grouping is reconstructed from conversation URLs when present, otherwise files are grouped by day. It only includes activity Google saved: chats while Gemini Apps Activity was off, temporary chats, and deleted chats are not there. Attachment files in the bundle are copied to `gemini/you@example.com/_attachments/` (with `--account-email`), but links back to the exact turn are best-effort. It is a snapshot; new chats need free Keepsake syncs or a new Takeout.

## Gemini Gems: rescue before your removal date

Separate from chat history, and time-sensitive: Google removed Gems from personal Gemini accounts on December 17, 2026 (read-only since November 17) and recreates them as skills, with Workspace accounts following in March and June 2027. GitHub, audio, and video files, legacy `.doc`/`.xls`/`.ppt` files, archives, and files over a skill's 100 MB limit do not carry over — and afterwards they cannot be downloaded from the Gem. If your Gems are still visible, the free rescue is manual: copy each Gem's name, description, and instructions into a file you control, and download every knowledge file individually. Keepsake does not reliably back up Gem definitions and does not download knowledge files, so do not rely on a chat backup for this. Full guide: [Gemini Gems are becoming skills — rescue your instructions and files](https://keepsake-backup.github.io/gemini-gems-rescue.html).

## ChatGPT: official export

Profile menu → **Settings → Data controls → Export data → Export**, confirm, and wait for the email/SMS download link (OpenAI says up to 7 days; link expires 24 hours after delivery). The ZIP contains chat history as JSON (`conversations.json` or numbered JSON files in large exports) plus other account data. Self-service export is not available in every workspace (Business/Enterprise go through an admin); the OpenAI Privacy Portal is the fallback route. Snapshot only — repeat to stay current.

## Claude: official export

On web or Claude Desktop (not iOS/Android): **Settings → Privacy → Export data**. Anthropic emails a download link; it expires 24 hours after delivery and you must be signed in to use it. Includes conversation and account data; it does not include contents of files you uploaded, and artifacts come as links/metadata rather than their contents. Team/Enterprise members may need an owner to enable member exports. Snapshot only.

## Grok: official account-data export

Grok has no per-chat export button. Use **Settings → Data Controls → Download account data** on grok.com (also reachable via the xAI account data page); xAI emails a ZIP whose `prod-grok-backend.json` holds conversations as raw, undocumented JSON. Complete but not human-readable, and a snapshot — request again for newer chats. Treat the whole archive as sensitive: account exports can contain session/billing data beside the chats.

## Muse: official export + converter

In Muse: **Settings → Data controls → Download your agent data**. The ZIP holds a `manifest.json` with every turn (text, time, channel) plus your workspace files. Convert it to readable Markdown with our free script: [muse-to-markdown.py](https://keepsake-backup.github.io/muse-to-markdown.py) (Python 3, standard library only, runs locally). `python3 muse-to-markdown.py muse-export.zip "AI chats archive"` It writes one file per transcript into `AI chats archive/muse/account-0/` and copies bundled workspace files, size-checked, into `muse/account-0/workspace/`. The export records no models or tool calls, and it is a snapshot — download again for newer chats. Treat the ZIP as sensitive: it contains your whole agent workspace.

## Hermes Agent: local data + converter

Hermes Agent (Nous Research) is self-hosted, so there is no export dance: every conversation Hermes lists — CLI and gateway platforms like Telegram or Discord — already lives on your machine in `~/.hermes/state.db` (SQLite; `$HERMES_HOME` if you moved it, `profiles/<name>/` for named profiles), with persona in `SOUL.md`, memory in `memories/MEMORY.md` and `memories/USER.md`, and skills under `skills/`. Convert it all to readable Markdown with our free script: [hermes-to-markdown.py](https://keepsake-backup.github.io/hermes-to-markdown.py) (Python 3, standard library only, runs locally, never modifies your Hermes data). `python3 hermes-to-markdown.py ~/.hermes "AI chats archive"` It writes one file per session into `AI chats archive/hermes/account-0/` (named profiles to `hermes/profile-<name>/`), plus an `_account.md` snapshot of persona and memory and copies of your `SKILL.md` files. It also accepts a `hermes backup` ZIP or a `hermes sessions export` JSONL file. Secrets are never copied — `.env`, `auth.json`, and config stay out, and credential-looking strings inside transcripts are redacted. Re-run it any time (or from cron) to stay current; your own notes in the files are preserved.

## So why pay?

Convenience, only. Paid Keepsake ($29 founding price once, regular $39; checkout takes card or crypto) syncs automatically while Chrome is open, backfills full history without the Takeout dance, and downloads attachments into your folder. If clicking Sync weekly and running an export now and then sounds fine, stay free — genuinely.

[Download Keepsake for Chrome — free](https://github.com/keepsake-backup/keepsake-backup.github.io/releases/download/v0.5.86/keepsake-v0.5.86.zip) [Download converter script](https://keepsake-backup.github.io/takeout-to-markdown.py) [Get a founding lifetime license — $29 by card or crypto, then $39](https://www.getly.store/product/keepsake-lifetime-license)

Keepsake reads through Gemini's internal web API, which Google can change; pacing is deliberately gentle and it stops on warning signals. Files already saved are plain Markdown either way. See the [FAQ](https://keepsake-backup.github.io/faq.html).

[Home](https://keepsake-backup.github.io/index.html) · [Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html) · [Export to Markdown](https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html) · [Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html) · [Takeout explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html) · [Set it up for a parent](https://keepsake-backup.github.io/set-it-up-for-a-parent.html) · [FAQ](https://keepsake-backup.github.io/faq.html) · [Privacy](https://keepsake-backup.github.io/privacy.html)

Keepsake is an independent tool for backing up your own AI chats. It is not affiliated with, endorsed by, or sponsored by Google. Gemini and Google Takeout are trademarks of Google LLC.
