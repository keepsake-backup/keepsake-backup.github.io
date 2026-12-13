# Installing Keepsake

Keepsake auto-backs up your Gemini, Grok, ChatGPT, and Claude
chats to a Markdown folder on your own computer. It is
distributed directly as a ZIP — there is no Chrome Web Store listing, and that is deliberate: no store
account, no gatekeeper, the same file for everyone.

Plainly, Keepsake is new: Gemini is live-proven; the other
providers are newer (mock-proven in tests, not yet live-proven
against real accounts). Check your first sync's saved count,
and keep your provider's own export as a backup until you've
seen a sync land correctly.

- **Free:** download the current `keepsake-vX.Y.Z.zip` from the
  [landing page](https://keepsake-backup.github.io/) (the version in
  the filename is whatever is current there).
- **Paid ($29 founding lifetime, regular $39):** the same ZIP plus a
  license key. Checkout is live on
  [Getly](https://www.getly.store/product/keepsake-lifetime-license)
  and takes card or crypto; the exact payment options are shown
  there before you pay — there is no need to buy crypto
  just for Keepsake. If you already installed the free
  version, you do not need to reinstall — just paste the key
  into Keepsake (see [Upgrading](#upgrading-to-paid-29-lifetime)).

Install is "Load unpacked": unzip somewhere permanent, turn on
Developer mode in your browser's extensions page, and point the
browser at the folder. It takes a few minutes and works in
Chrome, Edge, Brave, and Arc. Keepsake is built and tested in
Chrome; the other Chromium browsers support the same APIs and
should work the same way, but are not tested as thoroughly.
Updates are manual, but Keepsake notices them for you: it checks
a static version file on the website at most once a day (sending
nothing about you) and shows an ↑ badge and an update notice in
the side panel / setup page when a newer version exists —
download from the notice, replace the folder's contents, click
reload. The landing page shows the current version next to the
download, with a
SHA-256 checksum published next to the download
so you can verify the file you got.

![Keepsake sidebar in simple mode after a sync: one Gemini account, saved count, and auto-sync](assets/store/screenshot-1-auto-backup.png)

## Before you start

- Chrome, Edge, Brave, or Arc (any Chromium browser that
  supports Manifest V3 extensions and the File System Access
  API — folder picking needs it). Firefox and Safari do not
  support the folder-picking API Keepsake relies on.
- A signed-in session for each provider you want to archive
  ([Gemini](https://gemini.google.com), Grok, ChatGPT, or Claude)
  in that browser. Keepsake uses your existing sessions; it never
  asks for your password.
- One **archive folder** for your saved chats — for example a new
  `AI chats archive` folder inside Dropbox, iCloud Drive,
  Documents, or an Obsidian vault. You pick it during setup;
  Keepsake creates the provider / account / project subfolders
  inside it and writes nowhere else.
- Two folders, never the same one: the **extension folder** is
  where you unzip Keepsake itself and point Load unpacked; the
  **archive folder** is where your chats are saved. Name them
  differently (for example `Keepsake-extension` and
  `AI chats archive`) so you never mix them up. Keepsake reads
  only the provider you sync and writes only to the archive
  folder you choose; Developer mode is needed because this is a
  direct ZIP install, not a Web Store install, and no account —
  Web Store or Keepsake — is required.

## Install (Load unpacked)

1. Download the current `keepsake-vX.Y.Z.zip` — free from the
   [landing page](https://keepsake-backup.github.io/), or from your
   checkout delivery if you bought the paid license. Optionally
   verify the checksum published next to the download.
2. Unzip it somewhere you won't delete it — for example, a
   `Keepsake-extension` folder in Documents. That is the
   **extension folder**: the browser loads Keepsake from it, so
   it needs to stay put; don't run it from your Downloads
   folder and don't delete it after installing. It is not your
   archive folder — your saved chats go in a separate folder
   you choose during setup, and the two must never be the same
   folder.
3. Open your browser's extensions page:
   - Chrome: `chrome://extensions`
   - Edge: `edge://extensions`
   - Brave: `brave://extensions`
   - Arc: open the extensions page from the browser menu
     (Arc uses Chrome's extensions UI)
4. Turn on **Developer mode** (top-right corner in Chrome/Brave;
   left sidebar in Edge).
5. Click **Load unpacked** and select the extension folder —
   the one that directly contains `manifest.json`. If unzipping
   nested it (a folder inside a folder) or the browser says the
   manifest is missing, you picked the parent folder; go one
   level deeper, to the folder with `manifest.json` directly
   inside it.
6. Pin **Keepsake** to the toolbar (puzzle-piece icon → pin).
7. Continue to [First sync](#first-sync) below.

**Updating:** download the new ZIP, unzip it, and move the new
files into your existing extension folder, replacing the old
files. Don't delete the extension folder and don't remove the
extension from Chrome — your archive-folder choice, settings,
and license key are stored against this install and carry over
only if it stays in place. Then open the extensions page and
click the reload arrow on the Keepsake card. Your archive is
unaffected either way — it lives in your archive folder, not in
the extension folder. There are no
automatic updates in direct distribution, but Keepsake checks
the website's version file daily and shows an ↑ badge and an
update notice in the side panel / setup page when a new version
is out; updating is the first thing to
try if sync suddenly breaks (see
[Troubleshooting](#troubleshooting)).

Chrome may occasionally show a "Disable developer mode
extensions" prompt on startup. That's Chrome's standard nag for
any Load-unpacked extension, not a warning about Keepsake
specifically; choose to keep it.

## First sync

![Keepsake accounts view with Gemini, Grok, ChatGPT, and Claude cards and auto-sync schedule](assets/store/screenshot-3-set-and-forget.png)

1. Make sure you're signed in to
   [Gemini](https://gemini.google.com) in the same browser
   profile (or to Grok, ChatGPT, or Claude, if you pick one of
   those providers in step 3). If you aren't, Keepsake offers a
   sign-in button instead of **Sync**.
2. Click the Keepsake toolbar icon. In Chrome this opens the
   Keepsake **side panel**; first install also opens the setup
   page in a tab. *Expect: a Keepsake setup tab (and/or side
   panel) asking you to choose a folder — that tab staying open
   is normal.* In Edge, Brave, and Arc — where the side-panel
   API varies — the popup is the main surface and its **Setup**
   link opens the same setup page in a tab. Either way, setup
   stays open while you pick a folder (the popup closes when
   the folder picker opens, which is why setup doesn't live
   there).
3. In setup, choose one **archive folder** (the "base folder")
   for every provider and account. Create a new folder for your
   saved chats first if you don't have one yet — for example
   `AI chats archive`. **Never pick the extension folder** you
   loaded Keepsake from; the archive folder and the extension
   folder must not be the same folder. Already archiving into a
   folder with another name (such as “Gemini chats”)? Keep using
   it — upgrading never renames or moves your archive, and no
   migration is needed. If you do rename the folder yourself,
   pick it again with **Change base folder…** (see
   Troubleshooting). The **Accounts** list shows a card per
   provider/account, named by email (rename any card to e.g.
   "Work" or "Personal" — the name is only a label and never
   changes its folder). Open the card you want and optionally
   activate a license key.
   *Expect: Chrome asks you to confirm read/write access to the
   archive folder — click **Allow**.* You only do this once;
   Keepsake remembers the folder. (Chrome may occasionally ask
   you to re-confirm later — that's normal, see
   [Troubleshooting](#troubleshooting).)
4. Leave *Range* on **Since last sync (recommended)** and click
   **Sync now**.
   - *Expect: progress reading* Saving X of Y *(striped while
     Keepsake is still listing, because the total is a lower
     bound), then a done banner with the saved count. The side
     panel / account card then lists the last few chats saved,
     the last sync result, any errors, and how many of the
     account's conversations are saved. The installed version
     is shown next to the Keepsake name.*
   - On the **free** plan this covers conversations updated in
     the last 7 days, synced manually whenever you click Sync.
     *Expect: if it saves 0 but says some conversations were
     listed and all are older than the free 7-day window, that
     is the free window working as designed, not a failure —
     your chats exist, they're just older than 7 days. The
     paid plan covers full history.*
   - Each conversation is written to your folder as a `.md` file
     as it downloads, so you can watch the folder fill up.
   - *How long:* a first free sync (last 7 days) is usually a
     few minutes. A paid full-history backfill is deliberately
     gentle — spaced requests, cool-off breaks, a daily cap —
     so a large history can take hours and spread over days.
     Progress and Resume make it safe to stop and continue.
5. Open the folder and check a file: one Markdown file per
   conversation, named `YYYY-MM-DD Title (conversation-id).md`,
   with frontmatter and one section per turn.

![Example folder layout and one Markdown file per conversation, frontmatter included (synthetic example)](assets/store/screenshot-2-markdown-folder.png)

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
inside Keepsake: choose a folder to save into, or click
**Download ZIP instead**. Keepsake never starts a download on
its own.

**Folder layout:** everything archives inside the one archive
(base) folder, laid out by the **subfolder pattern** in setup
Advanced settings. The default pattern,
`{provider}/{account}/{project}`, lays every archive out as
provider/account inside the archive folder. The account folder
is the account email when the provider exposes it:
`gemini/you@example.com/`, `chatgpt/you@example.com/`,
`claude/you@example.com/`. Grok exposes no email, so it archives
to `grok/account-0/`; any account whose email Keepsake can't
see falls back to `account-0` (or `account-1`, … for another
Google account slot). Project chats land in
`projects/<name (id)>/` inside their archive (attachments in
`_attachments/` beside each chat). Older
archives keep their recorded paths and migrate on next save. You can reorder the
tokens or mix in your own folder names — for example
`AI chats/{provider}/{account}/{project}` — with a live
preview of example paths; all three tokens are required so
archives stay separated. Changing the pattern never moves or
deletes existing files: each chat moves to the new layout the
next time it is saved (old copy removed, your notes carried
over), and a full sync migrates everything at once. ZIP
exports use the same layout.

## Upgrading to paid ($29 founding lifetime, regular $39)

![Free-plan Keepsake popup with the license key field](assets/store/screenshot-4-private-by-design.png)

The paid plan adds auto-sync on a schedule (every 15 minutes,
hourly, every 6 hours, or daily, while Chrome is open),
full-history ranges (30 days, 90 days, *All available*, and
*Full sync once, then since last sync*), and attachment
downloads into an `_attachments/` subfolder.

1. Click **Upgrade to paid** in Keepsake's *Plan* section, or
   use the buy link on the
   [landing page](https://keepsake-backup.github.io/).
   Checkout is a one-time payment ($29 founding price for the
   first ~100 licenses, $39 regular after) through Getly, by
   card or crypto; the exact options are shown before you pay.
   There is no account and no subscription.
2. After payment, the storefront delivers the ZIP and a license key that
   starts with `KEEP-`. Save the key somewhere safe (a password manager is ideal) —
   with no account and no license server, a lost key can't be
   looked up for you, and your storefront order record is the only
   proof of purchase. There is no seat limit: the same key
   works on your other computers and after a reinstall. If
   you already installed the free version, keep that install;
   the key unlocks it in place.
3. Open Keepsake, paste the full key into the *License key*
   field, and click **Activate**. (Paste tolerates email line
   wrapping around the key.)
4. The *Plan* section should now read **Paid**. The
   key is verified on your computer — no account, no license
   server, works fully offline.
5. Recommended next step: set *Range* to **Full sync once, then
   since last sync** and click **Sync** once to backfill
   your whole history. When it completes cleanly, the range
   switches itself to *Since last sync* and hourly auto-sync
   (the default) keeps everything current from there.

Conversations first saved on the free plan are refetched after
upgrading so their attachments download too. Nothing you already
saved is ever deleted or locked by a tier change; removing the
key returns the install to the free plan, and the same key works
again if you paste it back.

## Troubleshooting

**Keepsake says I'm not signed in / offers a sign-in button.**
Keepsake uses your browser's existing provider sessions. Sign in
to that provider in the same Chrome profile, then reopen
Keepsake. If you use multiple Google accounts, each one gets its
own card in the **Accounts** list, named by its email — rename
cards so you can tell them apart at a glance, and check the
email on the card before syncing. Signed-in Google accounts are
detected automatically; *Detect signed-in* refreshes the list.
With the default subfolder pattern, each account archives into
its own folder inside the archive folder — named by the account
email when Keepsake can see it (`gemini/you@example.com/`), or
`account-N` when it can't (Grok is always `grok/account-0/`) —
each with its own sync history, so accounts never mix. (Google
account slots follow Chrome's sign-in order, which can change if
you sign accounts in or out — the email on the card is the
identity to trust.)

**Folder shows "(needs permission)", or the toolbar icon shows
"!".**
Chrome lets folder permission lapse, especially after restarts.
Open Keepsake and click **Grant folder permission to save** —
your captured chats are waiting inside the extension and nothing
has been lost. Opening Keepsake never downloads anything by
itself; if you'd rather not re-grant, **Download ZIP instead** is
the explicit way out. This is expected behaviour, not an error:
auto-sync captures keep happening, they just wait for permission
before writing.

**Sync seems stuck, or I closed Chrome mid-sync.**
Just press **Sync** again on that account's card — an interrupted
run resumes automatically, and the card also offers **Resume** /
**Discard** explicitly. Conversations already written to your
folder stay written, and re-running Sync skips unchanged
conversations. Errors are shown on the card and in the side
panel, with details, not swallowed.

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
Keepsake reads chats through each provider's internal web API,
which the provider can change at any time. If Sync breaks
after working before, that's the likely cause. Your existing archive is plain
Markdown in your folder and is unaffected either way. Check for
an updated version (updates are manual — see
[Install](#install-load-unpacked)), and if it's still broken,
report it to support with the error Keepsake shows (the side
panel has a copy-diagnostics button for exactly this).

**I moved or renamed my archive folder.**
Use **Change base folder…** in setup and pick the folder at
its new location. Note that changing folders resets Keepsake's memory of
what's saved, so the next sync writes a full copy into the
newly chosen folder.

## Support and refunds

Support: **slippery@muse.ai** — include what you clicked, the
error Keepsake showed, your browser, the Keepsake version
(shown next to the Keepsake name), and your
storefront order ID for key or refund questions. Never post your
license key publicly.

Refunds: within 30 days of purchase, if Keepsake does not work
for you, request one from your Getly order (My Library) or email
support with your order ID/receipt. Card refunds go
back to the original payment method where the payment processor
allows it. Crypto refunds are manual, not automatic: include the
wallet address you want the refund sent to (an address you control,
not an exchange deposit address), and the amount and address are
confirmed with you before sending. Full policy in the
[FAQ](https://keepsake-backup.github.io/faq.html).

---

Keepsake is not affiliated with, endorsed by, or sponsored by
Google, xAI, OpenAI, or Anthropic. Gemini, Grok, ChatGPT, and
Claude are trademarks of their respective owners.
