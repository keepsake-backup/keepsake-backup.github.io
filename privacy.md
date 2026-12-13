<!-- Canonical: https://keepsake-backup.github.io/privacy.html | Markdown twin generated from the HTML page; do not edit by hand. -->

[Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)
[Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html)
[FAQ](https://keepsake-backup.github.io/faq.html)
[Privacy](https://keepsake-backup.github.io/privacy.html)

# Privacy policy

Last updated: December 13, 2026.

Short version: Keepsake runs entirely on your computer. Your chats are never uploaded to us, because there is no "us" server to upload them to.

## What Keepsake accesses

Keepsake is a Chrome extension. When you run a sync — manually, or on the auto-sync schedule you set on the paid plan — it reads your conversations from the provider/account being synced — Gemini by default, or Grok, ChatGPT, or Claude for accounts you sync or include in auto-sync — through your existing signed-in session for that provider in your browser, using the same internal web API that provider's website itself uses. Opening Keepsake contacts only the selected provider; scheduled auto-sync (paid) contacts each provider/account you have synced or explicitly included, one at a time, and no account you have only looked at is ever contacted on a schedule. You can switch any account out of auto-sync in the popup or on its account card on the setup page. It can only see what your signed-in account can see, and only while you are signed in. If you are signed out, sync cannot run.

If Chrome is signed into more than one Google account, Keepsake can archive each account separately, from its card on the setup page's **Accounts** list, and the **Detect signed-in** button — only when you click it — checks which account slots are signed in by loading each slot's Gemini page in your browser. Detection reads only the slots it checks; a manual Sync reads only the account you clicked, and scheduled auto-sync reads only accounts you have synced or explicitly included, and each account's archive and sync history are kept separate on your computer. Nothing about your accounts is sent anywhere. Where a provider exposes the signed-in email address (Gemini best-effort; ChatGPT and Claude when signed in), Keepsake may show it on that account's card and in its own popup/side panel so you can tell accounts apart. It is never transmitted to us or any third party and never written into your archive; the one local exception is ChatGPT, whose short-lived access-token cache (below) keeps the email beside the token in session storage so the card can show it without re-probing.

To talk to a provider the way its own website does, Keepsake uses session material your browser already holds: your signed-in cookies, plus provider-issued tokens it reads from the provider (Gemini's page token, ChatGPT's short-lived access token, Claude's organization id). Those tokens, conversation metadata such as titles, and pacing state may be cached in Chrome's *session* storage — local to this browser profile, cleared when the browser closes, and cleared for an account when you remove it or reset Keepsake. They are sent only back to the provider that issued them, never to us or anyone else, and Keepsake never sees or stores your password.

## Why each permission and host

Chrome shows Keepsake's permissions as a list with no reasons attached, so here is the reason for each one. Host permissions only let Keepsake talk to that host; a host is contacted only when you sync (or auto-sync includes) that provider, download its attachments on the paid plan, or — for this website — run the daily update check.

- `storage` — settings, sync index, and unsaved chats waiting to be written, all local (see "What is stored locally").

- `alarms` — the paid auto-sync schedule and the once-a-day update check.

- `offscreen` — a hidden extension page that writes files to your chosen folder in the background, so auto-sync can save without a popup open.

- `downloads` — only for downloads you explicitly click: a ZIP export instead of a folder, or a verified update ZIP. Keepsake never downloads on its own.

- `sidePanel` — the setup/status side panel in Chrome.

- `gemini.google.com` — list and read your Gemini conversations (and notebooks/Gems chats) through your signed-in session, when you sync Gemini.

- `lh3.googleusercontent.com`, `lh3.google.com`, `contribution.usercontent.google.com` — Google hosts that serve Gemini's generated images and uploaded-file attachments; contacted only to download attachments on the paid plan.

- `grok.com` — list and read your Grok conversations through your signed-in session, when you sync Grok.

- `assets.grok.com` — Grok's attachment host; paid-plan attachment downloads only.

- `chatgpt.com` — list and read your ChatGPT conversations (and projects/memory snapshot) through your signed-in session, when you sync ChatGPT.

- `*.oaiusercontent.com` — OpenAI's attachment/generated-image hosts; paid-plan attachment downloads only.

- `claude.ai` — list and read your Claude conversations (and projects/memory snapshot) through your signed-in session, and download workspace/project files where Claude exposes them, when you sync Claude.

- `keepsake-backup.github.io` — this website: the daily `version.json` update check, and the update ZIP itself if you click to download it. Nothing about you is sent (see "Update checks").

That is the whole list. There is no permission for your browsing history, your tabs' contents, or any other site, and no host is contacted for a provider you don't sync.

## Where your data goes

Conversations are written as Markdown files to the folder you choose on your computer, or, if you explicitly click the ZIP option, downloaded as a ZIP file. Keepsake never starts a download on its own. Nothing about your chats — not the content, not titles, not counts — is sent to the developer or to any third party. The same goes for project bundles (`_project.md`: description, instructions and project memory where exposed, knowledge/source file names), the per-account memory snapshot (`_account.md`: saved memories and custom instructions, Claude memory and profile instructions, or Grok Skills, where the provider exposes them — refreshed into your folder on sync), the archive index and checksum manifest (`_index.md`, `_keepsake-manifest.json`, listing titles and paths), and anything you write in a file's **Your notes** section: all of it lives only in your folder. If you choose a folder inside a sync service such as Dropbox or iCloud Drive, that service will sync the files under its own terms; that is your choice of folder, not something Keepsake does.

## Attachments

On the paid plan, attachments and generated media in your conversations are downloaded from the syncing provider's hosts (the same hosts that serve them to that provider's website) into an `_attachments/` subfolder of your chosen folder, and linked locally from the Markdown. On the free plan, attachments are not downloaded; the Markdown links to the original provider URL instead. (Claude is partial: workspace files and project documents/PDFs download on the paid plan where Claude exposes them; other Claude attachment metadata stays linked, with any extracted text kept in the Markdown.) Attachment downloads go from the provider's servers to your computer. They do not pass through any server of ours.

## No accounts, no telemetry, no tracking

- No account is created, on either plan.

- There is no Keepsake server and no Keepsake account system. The only network request the extension makes on its own is the update check described below; everything else is your syncs to the accounts you sync or include in auto-sync and their attachment hosts, at your direction.

- No analytics, telemetry, crash reporting, or usage tracking is collected by the extension.

- This website is plain static HTML with no trackers, no analytics scripts, and no external fonts or CDNs.

## Update checks

Keepsake is installed directly rather than through a browser store, so Chrome cannot update it automatically. To let you know when a new version exists, the extension checks a small static file on this website (`version.json`, hosted on GitHub Pages) at most once a day. The check is a plain request for that file: it sends no account, no license key, no chat information, no identifier, and not even your installed version — the request is identical for every install, and the answer is the same file for everyone. As with visiting any website, the host (GitHub) can see the IP address and browser user-agent the request came from; Keepsake receives and stores none of that. If the check finds a newer version, the toolbar icon and popup show a notice. Nothing is downloaded unless you click the download button, and the downloaded ZIP is verified against the checksum published in that same file before it is saved. If you are offline, the check simply fails quietly and tries again later.

## License keys

The paid plan is unlocked by a license key: a signed code that Keepsake verifies offline, on your computer, using a public key built into the extension. Verifying a key makes no network request and sends nothing anywhere. Removing the key returns the install to the free plan.

Licenses are sold through Getly checkout, which takes card or crypto. That storefront processes the payment under its own privacy policy; Keepsake does not receive your payment details, and no Keepsake account is created by buying.

## What is stored locally

To work, the extension stores settings and bookkeeping locally on your computer, in Chrome's extension storage and IndexedDB: your chosen folder handle, sync range and schedule, account labels you set, your license key if you entered one, update-check and pending-run state, and a sync index recording which conversations have already been saved — including each saved conversation's title and filename, which powers the recently-saved list. Captures that could not be written yet (for example while folder permission has lapsed, or an interrupted run) wait locally as unsaved chats holding the full Markdown, titles included, and any downloaded attachment bytes, until you save them to your folder or a ZIP, resume, or discard them. Session-scoped caches (provider tokens, conversation metadata) are described above. All of this stays on your machine; removing an account forgets its index, unsaved chats, and session caches, and resetting Keepsake clears the lot — neither touches files already in your folder. Uninstalling the extension removes its local storage; the Markdown files in your folder remain yours and are not deleted.

One deliberate exception you control: **Copy diagnostics** (in Advanced) puts a small support summary on your clipboard — version, counts, and recent error text with emails, URLs' query strings, license keys, and token-shaped strings redacted. Nothing is sent unless you paste it somewhere yourself.

## Changes and contact

If this policy changes, the updated version will be posted on this page. The design constraint will not change: no account, no telemetry, your files on your machine, and the only request Keepsake makes on its own is the daily update check described above.

Questions about privacy: contact support at slippery@muse.ai.

See also the [FAQ](https://keepsake-backup.github.io/faq.html) and [how Keepsake works](https://keepsake-backup.github.io/index.html).

[Home](https://keepsake-backup.github.io/index.html) · [Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html) · [Export to Markdown](https://keepsake-backup.github.io/export-gemini-chats-to-markdown.html) · [Obsidian](https://keepsake-backup.github.io/gemini-chats-in-obsidian.html) · [Takeout explained](https://keepsake-backup.github.io/google-takeout-gemini-export.html) · [Set it up for a parent](https://keepsake-backup.github.io/set-it-up-for-a-parent.html) · [FAQ](https://keepsake-backup.github.io/faq.html) · [Privacy](https://keepsake-backup.github.io/privacy.html)

Keepsake is an independent tool for backing up your own AI chats. It is not affiliated with, endorsed by, or sponsored by Google. Gemini is a trademark of Google LLC.
