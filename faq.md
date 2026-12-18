<!-- Canonical: https://keepsake-backup.github.io/faq.html | Markdown twin generated from the HTML page; do not edit by hand. -->

[Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)
[Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html)
[FAQ](https://keepsake-backup.github.io/faq.html)
[Privacy](https://keepsake-backup.github.io/privacy.html)

# Frequently asked questions

The things that actually come up, answered plainly. For the short version of what Keepsake is, see the [home page](https://keepsake-backup.github.io/index.html); for what it does with your data, see the [privacy policy](https://keepsake-backup.github.io/privacy.html).

## How do I install Keepsake? Why is it not in the Chrome Web Store?

Keepsake is distributed directly as a ZIP: the free version downloads from this site, and the paid version is the same ZIP plus a license key delivered at checkout. To install, unzip it somewhere permanent, open your extensions page (`chrome://extensions`, `edge://extensions`, `brave://extensions`, or Arc's extensions page), turn on **Developer mode**, click **Load unpacked**, and select the unzipped extension folder — the one that directly contains `manifest.json` (if unzipping nested it, pick the inner folder). Your saved chats go in a separate archive folder you choose during setup; the two folders must never be the same. Skipping the store keeps Keepsake free of store accounts and gatekeepers; the trade-off is a few extra install steps and manual updates (replace the folder, click reload). Chrome may occasionally nag about developer-mode extensions — that is standard for any Load-unpacked install, not a warning about Keepsake. Keepsake is built and tested in Chrome; Edge, Brave, and Arc support the same extension and folder-picking APIs and should work the same way, but they are not tested as thoroughly. Firefox and Safari do not support the folder-picking API Keepsake relies on, so Keepsake does not run there. Step by step, with troubleshooting: [the install guide](https://github.com/keepsake-backup/keepsake-backup.github.io/blob/main/install-guide.md).

## Where is Keepsake's interface — popup, side panel, or setup page?

All three are the same Keepsake. In Chrome, clicking the toolbar icon opens the Keepsake **side panel** next to your tab, showing the account you have open (Gemini by default; Grok, ChatGPT, and Claude too) with its status, Sync, recently saved chats, and progress; it stays open while you pick a folder and while a sync runs. First install opens the setup page in a tab automatically: its **Accounts** list is a card per provider/account — **Sync now** on the card, **Open** for that account's folder, range, and plan settings, and an *Include in auto-sync* switch per card. In Edge, Brave, and Arc, where the side-panel API varies, the toolbar popup is the main surface and its **Setup** link opens the same setup page in a tab — folder picking lives there because Chrome closes the popup when the folder picker opens. Whichever surface you use, the folder, accounts, license, and sync state are shared. The footer shows your installed version and whether an update is available.

## Chrome keeps asking me to re-confirm folder permission. Is something broken?

No — that is Chrome, not Keepsake. Chrome grants extensions access to a folder for a limited time and may ask you to re-confirm it. When that happens, open the Keepsake popup and grant permission again; anything captured in the meantime is waiting inside the extension and will be written to your folder once permission is back. Opening the popup never downloads anything by itself, so there is no surprise ZIP.

## Sync says I am signed out, but I use Gemini every day.

Keepsake uses your signed-in Gemini session in the same Chrome profile the extension is installed in. If you use Gemini in a different profile, a different browser, or you have been signed out (password change, cookie cleanup), Keepsake cannot see your chats. Open Gemini in this Chrome profile, sign in with the account whose chats you want to back up, then run Sync again. If Chrome is signed into several Google accounts, check you are looking at the right account card — see below.

## Can Keepsake back up Grok, ChatGPT, or Claude too?

Yes — Gemini, Grok, ChatGPT, and Claude, each with a card in **Accounts** (the popup/side panel shows one account at a time, switchable with its *Provider* control). Sign in to that provider in the same Chrome profile first. Opening Keepsake contacts only the selected provider; scheduled auto-sync (paid) captures every provider/account you have synced or explicitly included, one at a time, each with its own range and pacing — uncheck *Include … in auto-sync* in the popup or *Include in auto-sync* on the account's card to leave an account to manual Sync, and each account's last auto-sync result is shown on its card and in the popup. One account failing or waiting to be saved does not block the others. Each provider archives separately inside the one base folder you pick, laid out by the subfolder pattern in setup (default `{provider}/{account}/{project}`: every archive is provider/account, e.g. `gemini/you@example.com`, `gemini/other@example.com` for another Google account, `grok/account-0`, and project chats sit in `projects/<name (id)>/` inside that; ZIP exports use the same layout) with its own sync history, under the same free/paid plan. You can reorder the pattern's tokens or mix in your own folder names — `AI chats/{provider}/{account}/{project}`, for example — with a live preview before saving; all three tokens are required so archives stay separated. Changing the pattern does not move or delete existing files: each chat moves to the new layout the next time it is saved (its old copy is then removed and your notes carried over), and running a full sync migrates everything at once. On the paid plan, Claude workspace files and project documents/PDFs download where Claude exposes them, while other Claude attachment metadata stays linked; Grok and ChatGPT attachments download like Gemini's.

## I use more than one Google account. Can Keepsake back up each one?

Yes. If Chrome is signed into more than one Google account, each gets its own card on the setup page's **Accounts** list — **Sync now** on a card archives that account, and **Open** shows its settings (the popup/side panel's *Account* control switches the account it shows); **Detect signed-in** lists the accounts Keepsake can reach and adds their cards. With the default subfolder pattern, your main account archives into `gemini/<your email>` and each other account into its own `gemini/<email>`, each with its own sync history inside the same base folder, so archives never mix; ZIP exports use the same layout. Account numbers follow Chrome's sign-in order and can change when accounts sign in or out, so if you add or remove an account, re-check the card before syncing. Manual Sync archives the account you clicked; paid auto-sync then covers every account you have synced or included, one at a time, so you do not have to sync each card by hand. Accounts you have only looked at are never contacted on a schedule.

## I have thousands of conversations. How long will the first sync take?

A while, on purpose. Keepsake uses the same unofficial web endpoints as the provider's own site (Gemini, Grok, ChatGPT, or Claude) — there is no official export API — so it paces itself like a person browsing to stay gentle on your account: spaced-out jittered requests, cool-off breaks between bursts (the UI counts them down, naming the provider), attachment downloads trickling slower, and a daily cap that spreads a huge backfill over several days. Progress and a time estimate are shown as conversations are found, files are written as they download, and an interrupted sync offers **Resume** rather than starting over. Later syncs are incremental, so the long run happens once.

## Could Keepsake get my account restricted?

No tool using an unofficial API can promise zero risk, so Keepsake is built to minimize it: conservative human-like pacing by default, no parallel bursts, scheduled syncs only during active hours (7am–11pm) unless you change that, and an immediate hard stop — with no retries — if the provider ever rate-limits it or shows a captcha / unusual-activity challenge, on any provider. In that case Keepsake tells you to check that provider in your browser and resume manually later. An opt-in *Go fast* option under Advanced relaxes the pacing after a warning; it is off by default because faster, more automated-looking traffic is exactly what could draw restrictions. You can stop any sync at any time; everything already saved stays saved.

## How do I get my license key, and how do I activate it?

After checkout, the checkout page (and your receipt email) delivers the same ZIP plus a license key starting with `KEEP-`. If you already installed the free version, keep that install — open Keepsake, paste the full key into the *License key* field in the popup's *Plan* row (or the setup page's *Plan* step), and click **Activate**. The plan should then read **Paid**. Activation is verified offline on your computer; there is no account and no activation server.

Save the key somewhere safe, like a password manager. Because there is no account and no license server, a lost key cannot be looked up for you — your checkout order record is the only proof of purchase, so keep that too and contact support if you lose the key. There is no seat limit or machine binding: the same key works on your other computers and browser profiles, and after a reinstall.

## My license key will not paste, or Keepsake says it is invalid.

A few things to check, in order:

- Paste the whole key, with nothing before or after it. Extra spaces or a line break copied from an email or checkout page are the usual culprit; Keepsake trims surrounding whitespace, but a key broken across lines in the middle will fail.

- Make sure you copied the key itself, not an order number or transaction ID from the checkout.

- Keys are verified offline, so there is no activation server to be down and no internet connection needed. If a complete, unbroken key still fails, contact support (below) with the checkout receipt — not the key in a public place.

Removing a key returns the install to the free plan and deletes nothing you saved. The same key can be pasted again later, including on a reinstall.

## Does auto-sync run when Chrome is closed?

No. Auto-sync (paid plan) runs on its schedule — every 15 minutes, hourly, every 6 hours, or daily — only while Chrome is open, capturing every configured account in sequence (selected first), each with its own range, pacing, and daily cap. That is a Chrome extension limitation, and it is also why the incremental design matters: each run only fetches new or updated conversations since the last one, so the first run after Chrome reopens catches up cheaply. If folder permission has lapsed in the meantime, the capture waits in the extension (the toolbar icon shows a **!**) until you open the popup and re-grant it.

## I never chose a folder. Where did my sync go?

Nowhere yet — by design. If you have not chosen a folder, a finished sync waits in the popup. Create a separate archive folder for your saved chats (for example `AI chats archive` — never the extension folder you loaded Keepsake from; they must not be the same folder) and choose it (an existing archive folder with another name, such as `Gemini chats`, keeps working — no rename or migration needed), or click **Download ZIP instead** to get a ZIP of the Markdown files. Keepsake never starts a download on its own; the ZIP only happens on your explicit click. The same applies to auto-sync captures that could not be written because folder permission lapsed.

## What happens to attachments and generated images?

On the free plan, attachments are linked to their original provider URL in the Markdown. Those links can expire, so free-plan archives are best for the text. On the paid plan, attachments and generated media are downloaded into an `_attachments/` subfolder and linked locally (images inline), so the archive is self-contained. If a file cannot be downloaded, the Markdown falls back to the original provider URL and a later sync retries. (Claude is partial: workspace files and project documents/PDFs download on the paid plan where Claude exposes them; other Claude attachment metadata stays linked.) Upgrading refetches conversations first saved on the free plan so their attachments download too.

## I resumed an old conversation. Will the backup notice?

Yes. A resumed conversation moves up Gemini's list with a new updated time, and Keepsake's *Since last sync* range includes a one-day safety overlap, so it is refetched and its file rewritten with the new turns. Unchanged conversations are skipped, so running Sync again is cheap and safe to repeat.

## Why plain Markdown files instead of a Keepsake app or database?

Because the archive should outlive the tool that made it. Keepsake follows Steph Ango's [“File over app”](https://stephango.com/file-over-app) philosophy: apps and companies are temporary, while files in open, easy-to-read formats have a chance to last. So Keepsake writes one plain-text Markdown file per conversation into your folder, with downloaded attachments as ordinary files beside it. There is no Keepsake library to log into, no proprietary database, and no export step if you leave.

The practical test is simple: delete Keepsake and the archive still works. Open it in Obsidian or any text editor, search it with grep, track it with git, back it up or sync it with whatever you already use, or feed it to your own scripts. The trade-off is that Keepsake does not provide its own search, tags, or reading app — your files and your tools do that job. And plain text is not invincible: it removes format lock-in, but you still need ordinary backups if the folder itself matters.

## What about projects, Gemini notebooks, and Gems?

New in 0.4.0: chats in a Claude, ChatGPT, or Grok project, a Gemini notebook, or with one of your own Gems archive into a `projects/<Name> (<id>)/` folder inside that provider/account archive, with `project` frontmatter, attachments in the project folder, and a `_project.md` bundle holding the description, instructions where the provider exposes them, and knowledge/source file names. The bundle refreshes on every sync; project chats follow the same time range as ordinary chats. Plainly: these project endpoints are not yet live-proven against real signed-in accounts — they are built from public research and mock tests. If one does not match what a provider returns, your ordinary chats still save, the project failure is counted and shown as a warning, and the next sync retries; nothing fails silently. ChatGPT/Claude project-file originals download where the provider exposes them; Gemini/Grok knowledge/source files are names only, so for Gems facing Google's removal (personal accounts December 17, 2026; Workspace March and June 2027), still do the manual rescue below.

## Does Keepsake back up saved memories and custom instructions?

Where the provider exposes them, yes. Each archive keeps an `_account.md` snapshot refreshed on sync: ChatGPT saved memories and custom instructions, Claude memory and profile instructions, and Grok Skills. Canvas documents, Claude artifacts, and Deep Research reports are saved as sections inside the conversation file, edited/regenerated alternate branches are preserved separately, and pinned/archived/starred flags are recorded in frontmatter. Gemini's Saved Info has no accessible endpoint we have found yet, so that piece is not captured today — Google Takeout remains the route for it.

## Can I write my own notes in a saved conversation?

Yes. Every conversation file ends with a divider, a `<!-- keepsake:user-notes -->` marker, and a **Your notes** heading. Write anything below the marker — takeaways, links, follow-ups — and when a later sync rewrites the file (new turns, a changed title), Keepsake replaces the generated conversation above the marker and keeps your notes verbatim, including when the file is renamed. Notes appended below a `---` divider or a **Your notes** heading in files saved before this existed are carried over too. Your notes live only in the file and are never uploaded anywhere.

## What does "lifetime" mean, exactly?

It means your key does not expire: no subscription, no renewal, no activation server that can switch it off — for as long as Keepsake is maintained and the provider you use still lets Keepsake reach your chats. It is not a promise that Google, xAI, OpenAI, or Anthropic will keep their unofficial web APIs working forever, and it is not a promise of indefinite updates from us. Those providers can change or block unofficial access at any time, sometimes permanently, and there may be no fix we can ship.

What we will do: make a genuine, best-effort attempt to restore compatibility when a provider changes something, and say plainly on this site if we cannot, or if we ever stop maintaining Keepsake or a provider. Your saved Markdown stays yours either way — plain files, no lock-in, nothing we can take back. The short version is also in the [license terms](https://keepsake-backup.github.io/terms.html).

If a provider permanently breaks Keepsake — or a breakage goes unresolved for 60 days, which we will treat the same way — or we end support for a provider you use, email support within 90 days of our announcement and we will refund you: in full if you bought within the previous 12 months, otherwise pro-rata over a 36-month expected life (so at 18 months, half). We will also point you at the free official-export route for that provider in our [free backup guide](https://keepsake-backup.github.io/free-backup-guide.html), so you are never left without a way to get your chats out.

## What if a provider changes its API and Keepsake breaks?

Honestly: it can happen. Keepsake reads your chats through each provider's internal web API — the same one that provider's own website uses — and Google, xAI, OpenAI, or Anthropic can change or block that access at any time, without notice. There is no official export API to build on instead. What that means in practice:

- Everything already saved stays saved. Your Markdown files are plain text in your folder; no breakage can take them away.

- A breakage window costs recency, not history: chats from before the break are already archived, and chats during the window can be fetched once sync works again, as long as they still exist in your provider account.

- Keepsake is built to fail loudly — a badge, a waiting capture, a visible error — rather than silently write garbage or pretend it synced.

We will make a best-effort attempt to fix breakage, but we will not promise permanence we cannot control, and "lifetime" does not mean indefinite updates. The promise is the files, which survive any breakage — plus the refund remedy above if a provider break is permanent.

## How do I pay — card or crypto? What about refunds?

The paid plan is a one-time lifetime license: $29 at the founding price for the first ~100 licenses, $39 regular after that. Same key, same features either way — founding buyers just pay less for backing Keepsake early. Checkout is handled by Getly and takes card or crypto: pay by card like anything else, or with crypto if you prefer — same price and same key either way, and the exact options are shown on the checkout page before you pay. If you pay with crypto, you will need a wallet holding the coin and network shown at checkout, plus a little of that network’s coin for the network fee; send the exact amount shown before the timer ends, and double-check the network, because crypto payments cannot be reversed by a bank. One payment either way, no subscription and no license server: you pay once, you get a signed key, and Keepsake verifies it offline on your computer.

[Get a founding lifetime license — $29 by card or crypto, then $39](https://www.getly.store/product/keepsake-lifetime-license)

So, plainly: try the free plan first and make sure Keepsake works with your account and your folder before paying. If you pay and Keepsake does not work for you — for example a key that will not verify — request a refund from your Getly library within 30 days of purchase and we will refund you. Separately, if a provider permanently breaks Keepsake (or a breakage goes unresolved for 60 days) or we end support for a provider you use, the lifetime remedy above applies: full refund within 12 months of purchase, pro-rata over 36 months after that, if you email within 90 days of our announcement.

How a refund actually happens: open the order in your Getly library and click *Request Refund* within 30 days of purchase — Getly reviews every request, and approved refunds go back through Getly to your original payment method where the payment processor allows it. Stuck, or past that window under the lifetime remedy above? Email support with your order ID or receipt instead. A delivered key cannot be switched off remotely, so a refund trusts you to remove the key (popup, *Plan*, *Remove key*); your archive stays untouched either way.

## How do updates work?

Keepsake is distributed directly rather than through a browser store, so Chrome cannot auto-update it — but Keepsake will tell you when a new version exists. Once a day at most, the extension checks a small static file on this site to see what the current version is. That check sends nothing about you: no account, no license key, no chat information, not even your installed version (see the [privacy policy](https://keepsake-backup.github.io/privacy.html)). If a newer version is out, the toolbar icon shows an **↑** and the popup shows an update panel.

To update, click **Download** in that panel — Keepsake verifies the ZIP against its published SHA-256 checksum before saving it — then unzip it and move the new files into your existing extension folder, replacing the old files (don't delete the extension folder and don't remove the extension), and click the reload arrow on Keepsake's card on your extensions page. Your folder choice, settings, archive, and license key carry over, because they are stored against the install, not inside the folder you replace. Chrome may ask you to re-confirm folder permission once; the folder itself is remembered. You can dismiss a version's notice in the popup, and a newer version will notice again. Updating is worth doing first if sync suddenly breaks, since a Google API change is the most likely cause. The landing page also shows the current version next to the download, with a checksum file, if you would rather fetch the ZIP yourself.

## Google is removing Gemini Gems. Does Keepsake save my Gems?

Not reliably, so plainly: Keepsake tries to save your own Gems' name, description, and instructions into a `_project.md` bundle, but that endpoint is not yet live-proven, and Keepsake does not download Gem knowledge files. Do not rely on it for this. Google says Gems on personal accounts (18+) became read-only on November 17, 2026 and were removed from Gemini Apps on December 17, 2026, automatically recreated as skills with supported files; Workspace accounts follow in March and June 2027. GitHub, audio, and video files, legacy `.doc`/`.xls`/`.ppt` files, archives, and anything over a skill's 100 MB file limit do not carry over, and once a Gem is gone its files cannot be downloaded from it. If your Gems are still visible, copy each Gem's name, description, and instructions into a file you control and download every knowledge file individually. Step by step, with sources: [Gemini Gems are becoming skills — rescue your instructions and files](https://keepsake-backup.github.io/gemini-gems-rescue.html).

## Is Keepsake affiliated with Google?

No. Keepsake is an independent tool that backs up your own AI chats, at your direction, through your own signed-in session. It is not affiliated with, endorsed by, or sponsored by Google. Gemini is a trademark of Google LLC, used here only to describe what Keepsake works with.

## How do I get support?

Contact support at slippery@muse.ai. Include what you clicked, what the popup said, your browser, the Keepsake version (shown on the extensions page), and whether you are on the free or paid plan. For a key or refund question, include your checkout order ID or receipt. Never post your license key publicly.

## Can I just do this for free?

Yes. Takeout (My Activity → Gemini Apps) exports your old Gemini history, our free [converter script](https://keepsake-backup.github.io/takeout-to-markdown.py) makes it Markdown, and free Keepsake covers the last 7 days if you click Sync regularly. Paid adds auto-sync, full-history backfill, and attachment downloads — convenience only. Full guide, including ChatGPT/Claude/Grok official exports: [Back up your AI chats for free](https://keepsake-backup.github.io/free-backup-guide.html).

Related: [How to back up your Gemini chat history](https://keepsake-backup.github.io/backup-gemini-chat-history.html) · [Gemini chats in Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html) · [Set it up for a parent](https://keepsake-backup.github.io/set-it-up-for-a-parent.html)

[Home](https://keepsake-backup.github.io/index.html) · [Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html) · [Export to Markdown](https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html) · [Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html) · [Takeout explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html) · [Set it up for a parent](https://keepsake-backup.github.io/set-it-up-for-a-parent.html) · [FAQ](https://keepsake-backup.github.io/faq.html) · [Privacy](https://keepsake-backup.github.io/privacy.html) · [License terms](https://keepsake-backup.github.io/terms.html)

Keepsake is an independent tool for backing up your own AI chats. It is not affiliated with, endorsed by, or sponsored by Google. Gemini is a trademark of Google LLC.
