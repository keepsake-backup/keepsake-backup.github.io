<!-- Canonical: https://keepsake-backup.github.io/ | Markdown twin generated from the HTML page; do not edit by hand. -->

[Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)
[Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html)
[FAQ](https://keepsake-backup.github.io/faq.html)
[Privacy](https://keepsake-backup.github.io/privacy.html)

# Auto-backup your Gemini chats to a Markdown folder.

If your Google account had a problem tomorrow, your Gemini history would go with it. Keepsake is a Chrome extension that saves every conversation as a plain Markdown file — one file per conversation — in a folder you choose, such as Dropbox, iCloud Drive, or Documents, and keeps that archive current on its own. Gemini is the headline; Grok, ChatGPT, and Claude chats back up the same way from their account cards on the setup page, all inside one base folder you pick, laid out by a subfolder pattern you can customize (the default keeps each archive separate, exactly where it has always been).

[Download free ZIP](https://github.com/keepsake-backup/keepsake-backup.github.io/releases/download/v0.5.7/keepsake-v0.5.7.zip)
[Get a founding lifetime license — $29, then $39 (checkout opening soon)](https://keepsake-backup.github.io/faq.html#paying)

Current version: 0.5.7. Verify the download against the [SHA-256 checksum](https://keepsake-backup.github.io/keepsake-v0.5.7.zip.sha256). Step-by-step setup: [install guide](https://github.com/keepsake-backup/keepsake-backup.github.io/blob/main/install-guide.md).

**Free:** manual sync of the last 7 days, no account, no card. **Paid, $29 founding price once** (first ~100 licenses; regular price $39): scheduled auto-sync, full-history backfill, and attachment downloads. Checkout is opening soon — the free download works today. We are setting up one checkout that takes card or crypto; the exact options will be shown there before you pay, so there is no need to buy crypto just for Keepsake. Want a note when checkout opens? Email [slippery@muse.ai](mailto:slippery@muse.ai?subject=Keepsake%20checkout). A license key simply unlocks the paid features in the same install, and the key is verified offline in the extension.

No account. No server. No telemetry. Your chats never leave your machine.

**Using Gemini Gems?** Google removes Gems from personal accounts on December 17, 2026 and recreates them as skills — but some knowledge files will not carry over, and after that date they cannot be downloaded from the Gem. Copy your instructions and download your files first, free: [Save your Gemini Gems before December 17](https://keepsake-backup.github.io/gemini-gems-rescue.html).

**File over app:** Keepsake's job is to turn chats trapped in someone else's product into ordinary files in your folder — then get out of the way. The archive does not need Keepsake, a Keepsake account, or a Keepsake database to remain readable.

Your browser does not support embedded video. [Download the demo (MP4, 51 seconds)](https://keepsake-backup.github.io/keepsake-demo.mp4).

53-second demo of the real extension (v0.5.6), recorded in a test profile. Captions burned in; no sound needed.

Keepsake lives in Chrome's sidebar next to Gemini — so you can see exactly which account you are backing up. Real Keepsake sidebar captured in a test profile beside a mock Gemini page; account details blurred.

Every account in one place, each with its own folder, saved count, and auto-sync switch — scheduled auto-sync captures every included account, one at a time. Real Keepsake accounts view captured in a test profile (mocked Gemini data; the other providers were not signed in there); account details blurred.

## What you actually get

Files like this, in your folder, readable in any text editor or Obsidian vault — no proprietary database, nothing to export later. This example is from a real test account: 3 conversations synced, 4 generated images downloaded into `_attachments/`.

```
Keepsake/
└── gemini/account-0/
    ├── 2026-12-11 Generate an image of a blue corn taco with crispy cheese ed… (20759fabdfac0bc2).md
    ├── 2026-12-11 Say hello in one word (03b09f193a8c9744).md
    ├── 2026-12-11 …one more conversation….md
    └── _attachments/
            ├── watermarked_img_4988079294335931830-dd15ebea.jpg
        ├── watermarked_img_2095753207327326569-ebcdc276.jpg
        ├── watermarked_img_1349699325903959735-ce6382a8.jpg
        └── watermarked_img_13191231303996163995-55dec7bc.jpg
```

One conversation, as saved — Markdown on the left, rendered preview on the right:

Code
Preview

### Markdown

```
---
platform: gemini
conversation_id: 20759fabdfac0bc2
title: "Generate an image of a blue corn taco with crispy cheese ed…"
url: https://gemini.google.com/app/20759fabdfac0bc2
created_at: 2026-12-11T18:30:00Z
updated_at: 2026-12-11T18:30:00Z
---

# Generate an image of a blue corn taco with crispy cheese ed…

## Turn · 2026-12-11 18:30:00

**User**

Generate an image of a blue corn taco with crispy cheese edges.

**Assistant**

http://googleusercontent.com/image_generation_content/0_1154

![watermarked_img_13191231303996163995.jpg](_attachments/watermarked_img_13191231303996163995-55dec7bc.jpg)
```

### Preview

**Generate an image of a blue corn taco with crispy cheese edges**

**User**
Generate an image of a blue corn taco with crispy cheese edges.

**Assistant**

The image lives in `_attachments/` beside the Markdown and is linked locally — it still renders years later, with no Google URL to expire.

Not a mockup: the actual files from a real test-account sync (one filename redacted), listed on the left, one conversation file verbatim on the right.

## Automatic. Yours. Complete.

### Automatic

On the paid plan, Keepsake syncs on a schedule — every 15 minutes, hourly, every 6 hours, or daily — while Chrome is open. Later syncs only fetch new or updated conversations, so frequent runs stay cheap. A backup that depends on remembering to click is not a backup.

### Yours

Plain `.md` files in your folder. No cloud copy held by us, no proprietary database, no lock-in. Search them with Obsidian, grep, git, your backup tool, or whatever you use next. If Keepsake disappeared tomorrow, your archive would still be readable in any text editor.

**Complete:** backfill your full history once on the paid plan, then stay current — including attachments and generated media saved alongside your chats, and including old conversations you resume later, which move up the list and are refetched. Scheduled auto-sync covers every provider/account you have synced or included, one at a time, with a per-account on/off switch — not just the one you last looked at. Honest caveat: Keepsake is early — attachment downloads and very large histories are still gaining real-world mileage, and a failed attachment stays linked to its original URL so a later sync can retry it.

**Manifest with checksums:** every sync writes `_keepsake-manifest.json` into your base folder — every saved file with conversation id, provider/account/project, updated time, size, and SHA-256 checksum. **Verify archive** in the sidebar recomputes every checksum and repairs missing or corrupt conversations by re-syncing them. The record travels with your files, not locked in a browser profile.

**Projects and your own notes:** project chats (Claude, ChatGPT, Grok), Gemini notebook chats, and chats with your own Gems archive into `projects/ ()/` folders with a `_project.md` bundle of description, instructions where exposed, and source-file names. New in 0.4.0 and honestly not yet live-proven against real accounts — if a project endpoint does not match, your ordinary chats still save and Keepsake warns instead of failing silently; knowledge-file originals are not downloaded yet. And every conversation file ends with a **Your notes** section below a divider: write anything there and later syncs keep it verbatim when they rewrite the conversation above it, even across title renames.

## File over app, on purpose

Apps and companies are temporary; useful files should not have to be. That is the idea behind Steph Ango's [“File over app”](https://stephango.com/file-over-app) philosophy, and it is the whole design constraint here. A Keepsake archive is not a library inside Keepsake. It is one plain-text Markdown file per conversation, with ordinary attachment files beside it, in a folder you control.

That choice has practical consequences. You can open the archive in Obsidian or any editor, search it with grep, version it with git, sync or back it up with tools you already trust, and point your own scripts at it. There is no database to migrate and no export step when you leave. If Keepsake stops being maintained — or a provider breaks sync — the files already saved remain exactly where they are, readable without us. Markdown is not magic, and no format can preserve a file you never back up, but plain text gives your chats a chance to outlive the app that created them and the tool that saved them.

## Free vs. paid

|  | Free | Paid — $29 founding, one-time, lifetime (regular $39) |
| --- | --- | --- |
| Sync | Manual, when you click Sync | Manual plus scheduled auto-sync of every configured account while Chrome is open |
| History | Conversations updated in the last 7 days | Full history backfill (30-day, 90-day, all available, custom ranges) |
| Attachments | Linked to their original Google URL (links can expire) | Downloaded into an _attachments/ folder and linked locally |
| Account | None, on either plan. No server, no telemetry. License keys are verified offline on your computer. |

Nothing you already saved is ever deleted or locked by a tier change. Removing a license key returns the install to the free plan; the key stays valid if you paste it again.

**What "lifetime" means:** your key never expires and there is no subscription — for as long as Keepsake is maintained and your provider still lets it reach your chats. Providers can change or block their unofficial web APIs at any time; we will make a best-effort attempt to fix breakage, but lifetime is not a promise of indefinite updates. If a provider break is permanent, there is a refund remedy. Plain-English details in the [license terms](https://keepsake-backup.github.io/terms.html) and [FAQ](https://keepsake-backup.github.io/faq.html).

[Download free ZIP](https://github.com/keepsake-backup/keepsake-backup.github.io/releases/download/v0.5.7/keepsake-v0.5.7.zip) [Get a founding lifetime license — $29, then $39 (checkout opening soon)](https://keepsake-backup.github.io/faq.html#paying)

## Install in a few minutes

Keepsake is distributed directly as a ZIP, not through the Chrome Web Store — that is what lets it work with no account and no server. The trade-off is one unfamiliar step below (**Developer mode** + **Load unpacked**); it takes about two minutes, needs no admin rights, and Chrome may occasionally remind you about developer-mode extensions. Tested in Chrome; Edge, Brave, and Arc use the same extension system and should work.

- Download the free ZIP above and unzip it somewhere you will not delete it (Documents works). Keepsake is distributed directly, not through a browser store.

- Open your extensions page — `chrome://extensions`, `edge://extensions`, `brave://extensions`, or Arc's extensions page — turn on **Developer mode**, click **Load unpacked**, and select the unzipped folder. Pin Keepsake to the toolbar.

- Make sure you are signed in to Gemini in that Chrome profile (or to Grok, ChatGPT, or Claude, if you pick one of those providers).

- Click the Keepsake icon, choose your base folder — create one named `Keepsake` if you don't have one yet (an existing folder with another name works too; nothing needs renaming) — and click **Sync**. Each conversation is written to your folder as it downloads.

- Optional, paid: paste your license key in the popup's *Plan* row, pick *Full sync once, then since last sync*, and set auto-sync to hourly. After that, you can stop thinking about it.

Setting this up for someone else? See [Set it up for a parent](https://keepsake-backup.github.io/set-it-up-for-a-parent.html).

## You can do this for free

Seriously: Google Takeout covers your old Gemini history, our [free converter script](https://keepsake-backup.github.io/takeout-to-markdown.py) turns it into Markdown, and free Keepsake syncs the last 7 days whenever you click Sync. Paid is convenience — auto-sync, in-app full backfill, attachment downloads — not a hostage situation. Step by step, including ChatGPT, Claude, and Grok official exports: [Back up your AI chats for free](https://keepsake-backup.github.io/free-backup-guide.html).

## Why not just export, or use Takeout?

One-click exporters save the chat you are looking at, when you remember. Google Takeout is a snapshot you request by hand, not a backup that stays current. Keepsake is the third thing: your whole history, kept current automatically, as files you own. Read the longer version in [How to back up your Gemini chat history](https://keepsake-backup.github.io/backup-gemini-chat-history.html), [Export Gemini chats to Markdown](https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html), and [Google Takeout Gemini export, explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html). Keeping notes in Obsidian? See [Gemini chats in Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html).

## How Keepsake compares

Checked December 11, 2026 against public vendor pages. Plenty of tools export a chat; fewer keep a whole archive current in a folder you own.

| Tool | Automatic folder backup | Providers | Price | Honest note |
| --- | --- | --- | --- | --- |
| Keepsake | Yes, paid, scheduled, every configured account | Gemini, Grok, ChatGPT, Claude | Free tier; $29 founding lifetime, then $39 | No account/server/telemetry — but direct-ZIP install; checkout opening soon |
| Carry | Yes, ~every 2 hours | All four | $79 once, trial only | Closest match; store install, stronger attachments, no permanent free tier |
| Chat to Markdown | Yes, scheduled | All four | $59 once; free capped at 10 chats | Store install; Pro needs sign-in |
| ChatArchivr | No, manual saving | All four | Free; $49/$99 lifetime | Generous free exporter; no whole-account backup, no uploaded files |
| AI Toolbox | No, manual export | All four, per-module pricing | $9.99/mo per module; $99 all-four lifetime on sale | 40K users, folders/search/prompts; some features process chat text on its servers |
| Backtrack | Yes, daily (Pro) | Claude only | $4.99 once | Great Claude-only deal; ZIP in Downloads, not your folder |
| XWX Backup | Yes, scheduled (Pro) | 11 platforms | $95.76/year | Broadest, but Windows-only subscription |
| Kept | Interval writes | All four + Kimi | Free, open source | Desktop app + sideloaded extension; backfill unclear |

Organization is file-native, not an in-extension library: every sync regenerates `_index.md` in your folder (stats, grouped links, duplicate flags), a checksum manifest you can verify, and Obsidian tags in each file's frontmatter. Rivals with built-in search and folders (AI Toolbox, ChatArchivr) are better if you want to live inside the extension; Keepsake bets you would rather search your own files.

More: [AI Exporter Hub alternative](https://keepsake-backup.github.io/ai-exporter-hub-alternative.html) · [Gistbox alternative](https://keepsake-backup.github.io/gistbox-alternative.html) · [AIChatCask alternative](https://keepsake-backup.github.io/aichatcask-alternative.html) · [BringMyChats alternative](https://keepsake-backup.github.io/bringmychats-alternative.html). Native exports compared: [Google Takeout](https://keepsake-backup.github.io/google-takeout-gemini-export.html) · [ChatGPT export](https://keepsake-backup.github.io/chatgpt-export.html) · [Claude export](https://keepsake-backup.github.io/claude-export.html) · [Grok download](https://keepsake-backup.github.io/grok-download.html).

## Questions, briefly

**Does Keepsake upload my chats anywhere?** No. It uses your existing signed-in session in your browser — Gemini by default, or Grok, ChatGPT, or Claude if you select one — and writes only to the folder you pick. Opening Keepsake contacts only the selected provider; scheduled auto-sync (paid) contacts each account you have synced or included, one at a time, and you can switch any account out of auto-sync. See the [privacy policy](https://keepsake-backup.github.io/privacy.html).

**Which chats can it back up?** Gemini first, including multiple signed-in Google accounts (each archives separately). The setup page's **Accounts** list also has Grok, ChatGPT, and Claude cards, each with its own sync history inside your one base folder, separated by the subfolder pattern (customizable in setup, with a live preview; changing it never moves existing files until they next save). The same free/paid plan applies to every provider.

**What if a provider changes something and sync breaks?** Keepsake reads chats through the same internal web API each provider's own site uses, and Google, xAI, OpenAI, or Anthropic can change or block that at any time. We will make a best-effort attempt to fix it, but we will not promise permanence we cannot control. What we can promise is the files: everything already saved stays saved, in plain Markdown, whatever happens. More in the [FAQ](https://keepsake-backup.github.io/faq.html) and [license terms](https://keepsake-backup.github.io/terms.html).

**Do I need crypto to buy Keepsake?** No — and checkout is not open yet. We are setting up one checkout that takes card or crypto, so you will be able to pay by card like anything else; the exact options will be shown before you pay. Either way it is one payment, no subscription and no license server: your key is a signed code verified offline. See [paying and refunds in the FAQ](https://keepsake-backup.github.io/faq.html#paying).

**What if it doesn't work for me?** The free tier runs on your real chats before you pay anything. Paid licenses have a 14-day refund policy — details in the [FAQ](https://keepsake-backup.github.io/faq.html).

**Can I use my key on another computer?** Yes. There is no seat limit and no activation server; paste the same key into another install. Keep a copy somewhere safe — with no account, a lost key cannot be looked up for you.

**Who do I ask for help?** Email [slippery@muse.ai](mailto:slippery@muse.ai). One person reads it.

[Download free ZIP](https://github.com/keepsake-backup/keepsake-backup.github.io/releases/download/v0.5.7/keepsake-v0.5.7.zip) [Get a founding lifetime license — $29, then $39 (checkout opening soon)](https://keepsake-backup.github.io/faq.html#paying)

[Home](https://keepsake-backup.github.io/index.html) · [Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html) · [Export to Markdown](https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html) · [Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html) · [Takeout explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html) · [Set it up for a parent](https://keepsake-backup.github.io/set-it-up-for-a-parent.html) · [FAQ](https://keepsake-backup.github.io/faq.html) · [Privacy](https://keepsake-backup.github.io/privacy.html) · [License terms](https://keepsake-backup.github.io/terms.html)

Keepsake is an independent tool for backing up your own chats. It is not affiliated with, endorsed by, or sponsored by Google, xAI, OpenAI, or Anthropic. Gemini is a trademark of Google LLC.
