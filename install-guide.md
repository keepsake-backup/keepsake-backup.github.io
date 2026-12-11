# Installing Keepsake

Keepsake auto-backs up your Gemini chats to a Markdown folder on
your own computer. It is distributed directly as a ZIP — there is
no Chrome Web Store listing, and that is deliberate: no store
account, no gatekeeper, the same file for everyone.

- **Free:** download `keepsake.zip` from the landing page:
  `https://keepsake-backup.github.io/keepsake.zip`
- **Paid ($29 founding lifetime, regular $39):** the same ZIP plus a license key,
  delivered through the SwapSS storefront after crypto payment.
  Checkout is opening soon; until the buy link is live on the
  [landing page](https://keepsake-backup.github.io/), the
  free version is the way in. If you already installed the free
  version, you do not need to reinstall — just paste the key
  into the popup (see [Upgrading](#upgrading-to-paid-29-lifetime)).

Install is "Load unpacked": unzip somewhere permanent, turn on
Developer mode in your browser's extensions page, and point the
browser at the folder. It takes a few minutes and works in
Chrome, Edge, Brave, and Arc. Keepsake is built and tested in
Chrome; the other Chromium browsers support the same APIs and
should work the same way, but are not tested as thoroughly.
Updates are manual, but Keepsake notices them for you: it checks
a static version file on the website at most once a day (sending
nothing about you) and shows an ↑ badge and popup panel when a
newer version exists — download from the panel, replace the
folder's contents, click reload. The landing page shows the current
version (0.1.2) next to the download, with a
[SHA-256 checksum](https://keepsake-backup.github.io/keepsake.zip.sha256)
so you can verify the file you got.

![Keepsake popup and the Markdown folder it fills](../assets/store/screenshot-1-auto-backup.png)

## Before you start

- Chrome, Edge, Brave, or Arc (any Chromium browser that
  supports Manifest V3 extensions and the File System Access
  API — folder picking needs it). Firefox and Safari do not
  support the folder-picking API Keepsake relies on.
- A signed-in [Gemini](https://gemini.google.com) session in that
  browser. Keepsake uses your existing session; it never asks for
  your password.
- A folder for the archive — for example a new `Gemini Chats`
  folder inside Dropbox, iCloud Drive, Documents, or an Obsidian
  vault. You pick it during setup; nothing is written anywhere
  else.

## Install (Load unpacked)

1. Download `keepsake.zip` — free from the landing page
   (`https://keepsake-backup.github.io/keepsake.zip`), or from your SwapSS delivery if you
   bought the paid license. Optionally verify the checksum
   published next to the download.
2. Unzip it somewhere you won't delete it — for example, a
   `Keepsake` folder in Documents. The browser loads the
   extension from that folder, so it needs to stay put; don't
   run it from your Downloads folder and don't delete it after
   installing.
3. Open your browser's extensions page:
   - Chrome: `chrome://extensions`
   - Edge: `edge://extensions`
   - Brave: `brave://extensions`
   - Arc: open the extensions page from the browser menu
     (Arc uses Chrome's extensions UI)
4. Turn on **Developer mode** (top-right corner in Chrome/Brave;
   left sidebar in Edge).
5. Click **Load unpacked** and select the unzipped folder — the
   one that directly contains `manifest.json`. If the browser
   says the manifest is missing, you picked the parent folder;
   go one level deeper.
6. Pin **Keepsake** to the toolbar (puzzle-piece icon → pin).
7. Continue to [First sync](#first-sync) below.

**Updating:** download the new ZIP, unzip it over the same folder
(replace the files), then open the extensions page and click the
reload arrow on the Keepsake card. Your folder choice, settings,
archive, and license key are unaffected — the archive lives in
the folder you chose, not in the extension. There are no
automatic updates in direct distribution, but Keepsake checks
the website's version file daily and shows an ↑ badge and popup
panel when a new version is out; updating is the first thing to
try if sync suddenly breaks (see
[Troubleshooting](#troubleshooting)).

Chrome may occasionally show a "Disable developer mode
extensions" prompt on startup. That's Chrome's standard nag for
any Load-unpacked extension, not a warning about Keepsake
specifically; choose to keep it.

## First sync

![The popup: folder, range, auto-sync, and plan](../assets/store/screenshot-3-set-and-forget.png)

1. Make sure you're signed in to
   [Gemini](https://gemini.google.com) in the same browser
   profile (or to Grok, ChatGPT, or Claude, if you pick one of
   those providers in step 3). If you aren't, Keepsake offers a
   sign-in button instead of **Sync**.
2. Click the Keepsake toolbar icon. In Chrome this opens the
   Keepsake **side panel**; first install also opens the setup
   page in a tab. In Edge, Brave, and Arc — where the side-panel
   API varies — the popup is the main surface and its **Setup**
   link opens the same setup page in a tab. Either way, setup
   stays open while you pick a folder (the popup closes when
   the folder picker opens, which is why setup doesn't live
   there).
3. In setup, choose one **base folder** for every provider and
   account (create it first if needed), confirm the provider
   (Gemini by default; the *Provider* picker in the side
   panel/setup page and the popup also offers Grok, ChatGPT,
   and Claude) and Google account, optionally activate
   a license key, and run the first sync from the same page.
   Chrome asks you to confirm read/write access — allow it. You
   only do this once; Keepsake remembers the folder. (Chrome may
   occasionally ask you to re-confirm later — that's normal, see
   [Troubleshooting](#troubleshooting).) Progress shows
   *Saving X of Y*; afterwards the popup/panel lists the last
   few chats saved, the last sync result, and how many of the
   account's conversations are saved.
4. Leave *Range* on **Since last sync (recommended)** and click
   **Sync**.
   - On the **free** plan this covers conversations updated in
     the last 7 days, synced manually whenever you click Sync.
   - Each conversation is written to your folder as a `.md` file
     as it downloads, so you can watch the folder fill up.
5. Open the folder and check a file: one Markdown file per
   conversation, named `YYYY-MM-DD Title (conversation-id).md`,
   with frontmatter and one section per turn.

![One Markdown file per conversation, frontmatter included](../assets/store/screenshot-2-markdown-folder.png)

**Gentle pacing:** Keepsake uses each provider's unofficial web
endpoints, so it syncs like a person browsing on every
provider — jittered spaced requests, cool-off breaks between
bursts (counted down in the UI, naming the provider), a daily
cap that spreads huge backfills over days, and scheduled syncs
only during active hours (7am–11pm) by default. If the provider
ever rate-limits it or shows a captcha / unusual-activity
challenge, the sync stops immediately, retries nothing, and
asks you to check that provider in your browser and resume
manually later. *Advanced → Go fast* relaxes pacing after a warning; it
is off by default because faster traffic could risk account
restrictions.

Running Sync again is cheap and safe to repeat: Keepsake
remembers what it has already saved and only fetches new or
updated conversations. If you change the destination folder, that
memory resets so the new folder gets a full copy — nothing in the
old folder is touched.

If you sync before choosing a folder, the finished capture waits
in the popup: choose a folder to save into, or click **Download
ZIP instead**. Keepsake never starts a download on its own.

**Folder layout:** everything archives inside the one base
folder, laid out by the **subfolder pattern** in setup step 1.
The default pattern, `{provider}/{account}/{project}`, keeps
the original layout: Gemini account 0 in the base folder
itself, extra Google accounts in `account-N/`, Grok/ChatGPT/
Claude in `grok/` / `chatgpt/` / `claude/`, and project chats
in `projects/<name (id)>/` inside their archive (attachments
in `_attachments/` beside each chat). You can reorder the
tokens or mix in your own folder names — for example
`AI chats/{provider}/{account}/{project}` — with a live
preview of example paths; all three tokens are required so
archives stay separated. Changing the pattern never moves or
deletes existing files: each chat moves to the new layout the
next time it is saved (old copy removed, your notes carried
over), and a full sync migrates everything at once. ZIP
exports use the same layout.

## Upgrading to paid ($29 founding lifetime, regular $39)

![Free plan with the license key field](../assets/store/screenshot-4-private-by-design.png)

The paid plan adds auto-sync on a schedule (every 15 minutes,
hourly, every 6 hours, or daily, while Chrome is open),
full-history ranges (30 days, 90 days, *All available*, and
*Full sync once, then since last sync*), and attachment
downloads into an `_attachments/` subfolder.

1. Click **Upgrade to paid** in the popup's *Plan* section, or
   use the buy link on the
   [landing page](https://keepsake-backup.github.io/)
   (checkout opening soon). Checkout is a one-time payment ($29 founding price for the first ~100 licenses, $39 regular after)
   in crypto through SwapSS; there is no account and no
   subscription.
2. After payment, SwapSS delivers the ZIP and a license key that
   starts with `KEEP-`. Save the key somewhere safe (a password manager is ideal) —
   with no account and no license server, a lost key can't be
   looked up for you, and your SwapSS order record is the only
   proof of purchase. There is no seat limit: the same key
   works on your other computers and after a reinstall. If
   you already installed the free version, keep that install;
   the key unlocks it in place.
3. Open the Keepsake popup, paste the full key into the
   *License key* field, and click **Activate**.
4. The *Plan* section should now read **Paid**. The
   key is verified on your computer — no account, no license
   server, works fully offline.
5. Recommended next step: set *Range* to **Full sync once, then
   since last sync (paid)** and click **Sync** once to backfill
   your whole history. When it completes cleanly, the range
   switches itself to *Since last sync* and hourly auto-sync
   (the default) keeps everything current from there.

Conversations first saved on the free plan are refetched after
upgrading so their attachments download too. Nothing you already
saved is ever deleted or locked by a tier change; removing the
key returns the install to the free plan, and the same key works
again if you paste it back.

## Troubleshooting

**The popup says I'm not signed in / offers "Sign in to Gemini".**
Keepsake uses your browser's Gemini session. Sign in at
[gemini.google.com](https://gemini.google.com) in the same Chrome
profile, then reopen the popup. If you use multiple Google
accounts, pick the account in the popup's *Account* row (or
click *Detect signed-in* to see which accounts Keepsake can
reach). With the default subfolder pattern, account 0 (the
default account) archives into your base folder itself and
every other account into its own `account-N` subfolder, each
with its own sync history, so accounts never mix. Account numbers follow Chrome's
sign-in order (the `N` in `gemini.google.com/u/N/`) and can
change if you sign accounts in or out — after doing so, check
the selected number still matches the account you mean before
syncing.

**Folder shows "(needs permission)", or the toolbar icon shows
"!".**
Chrome lets folder permission lapse, especially after restarts.
Open the popup and click **Grant folder permission to save** —
your captured chats are waiting inside the extension and nothing
has been lost. Opening the popup never downloads anything by
itself; if you'd rather not re-grant, **Download ZIP instead** is
the explicit way out. This is expected behaviour, not an error:
auto-sync captures keep happening, they just wait for permission
before writing.

**Sync seems stuck, or I closed Chrome mid-sync.**
Reopen the popup and click **Resume** — it picks up where it left
off. Conversations already written to your folder stay written,
and re-running Sync skips unchanged conversations.

**My license key "didn't verify".**
Paste the *full* key from your purchase, including the `KEEP-`
prefix, with no extra spaces or line breaks (copy it again from
the storefront's delivery page or your saved copy). Keys are
verified offline, so this is never a server or network problem —
it's a mistyped, truncated, or wrong-product key. If a freshly
copied key still fails, contact support with your storefront
order details (never post the key publicly).

**A paid range or auto-sync frequency does nothing.**
On the free plan, paid controls are labelled "(paid)" rather than
hidden: the setting is kept, scheduled captures pause, and manual
Sync covers the last 7 days. It takes effect as-is if you
upgrade. Check the *Plan* section to see which tier you're on.

**Attachments are links instead of files.**
That's the free plan: attachments and generated media are linked
to their original Google URL, and those links can expire. On the
paid plan they download into `_attachments/` and are linked
locally; if a download fails, the Markdown keeps the remote link
and a later sync retries.

**Sync suddenly stopped working entirely.**
Keepsake reads chats through Gemini's internal web API, which
Google can change at any time. If Sync breaks after working
before, that's the likely cause. Your existing archive is plain
Markdown in your folder and is unaffected either way. Check for
an updated version (updates are manual — see
[Install](#install-load-unpacked)), and if it's still broken,
report it to support with what the popup shows.

**I moved or renamed my archive folder.**
Use **Change base folder…** in setup and pick the folder at
its new location. Note that changing folders resets Keepsake's memory of
what's saved, so the next sync writes a full copy into the
newly chosen folder.

## Support and refunds

Support: **slippery@muse.ai** — include what you clicked, what
the popup said, your browser, the Keepsake version, and your
SwapSS order ID for key or refund questions. Never post your
license key publicly.

Refunds: within 14 days of purchase, if Keepsake does not work
for you, email support with your order ID/receipt and the wallet
address you want the refund sent to (an address you control, not
an exchange deposit address). Crypto refunds are manual, not
automatic; the amount and address are confirmed with you before
sending. Full policy in the
[FAQ](https://keepsake-backup.github.io/faq.html).

---

Keepsake is not affiliated with, endorsed by, or sponsored by
Google. Gemini is a trademark of Google LLC.
