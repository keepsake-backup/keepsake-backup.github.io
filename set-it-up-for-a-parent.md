<!-- Canonical: https://keepsake-backup.github.io/set-it-up-for-a-parent.html | Markdown twin generated from the HTML page; do not edit by hand. -->

**[Keepsake](https://keepsake-backup.github.io/index.html)**

[Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)
[Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html)
[FAQ](https://keepsake-backup.github.io/faq.html)
[Privacy](https://keepsake-backup.github.io/privacy.html)

# Set it up for a parent

Plenty of people use Gemini every day — for recipes, letters, research, planning, questions they would never think to save — and would never export any of it by hand. If that is someone in your family, Keepsake is built so you can set it up once, on their computer, and then neither of you has to think about it again.

## Why this works for someone non-technical

- **Nothing to remember.** On the paid plan, auto-sync runs on a schedule while Chrome is open. There is no export step, no button they need to press, no routine to teach.

- **Nothing to log into.** No Keepsake account, no password, no server. It uses the Gemini session they are already signed in to, and writes plain Markdown files to a folder on their computer.

- **Failures wait politely.** If Chrome asks to re-confirm folder permission, captures wait inside the extension with a **!** on the toolbar icon instead of erroring, downloading things, or losing chats. Opening the popup and re-granting permission — something you can talk them through, or do on your next visit — writes everything waiting.

- **The archive is just files.** If anything ever goes wrong with the extension, the chats already saved are readable Markdown in a normal folder. Nothing is locked in a database or held hostage by a subscription.

## The one-time setup (about ten minutes, mostly waiting)

- **On their computer, in their Chrome profile:** install Keepsake and pin it to the toolbar so it is visible. Make sure Gemini is signed in with their account in that profile.

- **Choose the folder together.** Somewhere that is already backed up is ideal — a folder in Dropbox or iCloud Drive, or Documents if that is what they have. Name it something obvious, like `Gemini chats`. Show them where it is; being able to open the folder and see their conversations as files is the moment it clicks.

- **Run the free sync first.** Click **Sync** and let the last 7 days land in the folder. Open one file together so they see it is just their chat, as text.

- **Add the license.** The paid plan is a one-time lifetime license — $29 founding price for the first ~100 licenses, $39 regular after — sold for crypto, verified offline — no account in their name, nothing renewing, no card on file. Paste the key in the popup's *Plan* row (or the setup page's *Plan* step) yourself; they never need to handle it.

- **Backfill and automate.** Choose *Full sync once, then since last sync* and click Sync. With a long history this first run can take a while — start it, let it run, check back. Then set auto-sync to *Every hour*. After the full sync completes cleanly, the range switches itself to incremental, and hourly runs only fetch what is new.

- **Leave a note.** One line is enough: "Your Gemini chats back themselves up to the `Gemini chats` folder. If the Keepsake icon ever shows a **!**, click it and allow folder access — or just call me." Put the [FAQ](https://keepsake-backup.github.io/faq.html) link with it.

[Download free ZIP](https://github.com/keepsake-backup/keepsake-backup.github.io/releases/download/v0.5.5/keepsake-0.5.5-chrome.zip) [Get a founding lifetime license — $29, then $39 (checkout opening soon)](https://keepsake-backup.github.io/faq.html#paying)

Direct download, no browser store: unzip, turn on Developer mode in Chrome, Edge, Brave, or Arc, and Load unpacked. Free version first; the paid license key unlocks the same install.

## What to tell them (and what not to promise)

"Everything you ask Gemini gets saved as a file in this folder, automatically. If anything ever happens to your account, your conversations are still here. You do not need to do anything."

That is accurate. What not to promise: that it will work forever untouched. Keepsake reads chats through Gemini's internal web API, which Google can change; if that happens, sync pauses (visibly, not silently) until it is fixed, and everything already saved stays saved. Auto-sync also only runs while Chrome is open, so a computer that stays off for a month catches up when Chrome next runs, as long as the chats are still in the account. The [FAQ](https://keepsake-backup.github.io/faq.html) covers the realistic hiccups — folder permission, signed-out sessions, the waiting-capture badge — in language you can forward as-is.

## A note on privacy, since it is their chats

Keepsake has no server and collects no telemetry; chats go from their signed-in Gemini session to their folder and nowhere else. You setting it up does not give you access to their archive — unless the folder you chose is one they share with you, which is a family decision, not a product feature. Details in the [privacy policy](https://keepsake-backup.github.io/privacy.html).

Doing this for yourself instead? Start with [How to back up your Gemini chat history](https://keepsake-backup.github.io/backup-gemini-chat-history.html). Keeping notes in Obsidian? [Gemini chats in Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html).

[Home](https://keepsake-backup.github.io/index.html) · [Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html) · [Export to Markdown](https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html) · [Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html) · [Takeout explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html) · [Set it up for a parent](https://keepsake-backup.github.io/set-it-up-for-a-parent.html) · [FAQ](https://keepsake-backup.github.io/faq.html) · [Privacy](https://keepsake-backup.github.io/privacy.html)

Keepsake is an independent tool for backing up your own Gemini chats. It is not affiliated with, endorsed by, or sponsored by Google. Gemini is a trademark of Google LLC.
