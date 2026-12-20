<!-- Canonical: https://keepsake-backup.github.io/gemini-gems-rescue.html | Markdown twin generated from the HTML page; do not edit by hand. -->

[Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html)
[Free route](https://keepsake-backup.github.io/free-backup-guide.html)
[FAQ](https://keepsake-backup.github.io/faq.html)
[Privacy](https://keepsake-backup.github.io/privacy.html)

# Gemini Gems are becoming skills — rescue your instructions and files

Google is replacing Gems with skills. On personal Google accounts (18 and over), Gems became read-only on November 17, 2026, and Google said it would remove them from Gemini Apps on **December 17, 2026**, automatically recreating each Gem as a skill — so if your Gems are still visible, rescue them now, today. Workspace accounts follow later: March 2027 for business, enterprise, and non-profit, June 2027 for education. The catch is the files: some knowledge files do not carry over, and once your Gems are gone you can no longer download those files from them. A few minutes per Gem keeps your own copy no matter what the conversion does.

**Do this first, it is free and it is the part no tool can do for you:** for every Gem you care about, copy its name, description, and instructions into a file you control, and download every knowledge file attached to it. Keepsake backs up your Gemini *conversations*; it also tries to save your own Gems' instructions into a `_project.md` bundle, but that is not yet live-proven and it does not download Gem knowledge files — so do not rely on Keepsake (or any chat backup) for this.

## What Google says happens, and when

| When | What changes |
| --- | --- |
| November 17, 2026 | Personal accounts, 18 and over: Gems transition to skills and become read-only. You can still access your Gems, but cannot use or edit them, or create new ones. |
| December 17, 2026 | Gems are removed from Gemini Apps. You will no longer be able to access your Gems. Google says it will automatically recreate your Gems as skills, with supported files and sharing permissions carried over. |
| March 2027 | Workspace business, enterprise, and non-profit accounts. |
| June 2027 | Workspace education accounts. |
| Later, no date given | Personal accounts under 18. |

A skill is reusable custom instructions you invoke inside any Gemini chat — type `/` (Google says this will soon become `@`) followed by the skill's name, let Gemini apply it automatically when relevant, or stack several skills in one chat. That is genuinely more flexible than a Gem's separate chat. It is not identical, though: Google says skills do not yet work with features like Canvas and Deep Research, and most default Gem tools — create video, create music, Canvas, Deep Research, Guided Learning — do not work with skills for now. Skills also have no dedicated page listing recent chats that used them.

## What will not carry over

Google is explicit that some files will be left out of the automatic conversion:

- **GitHub files**

- **Audio files**

- **Video files**

- **Legacy Microsoft Office formats:** `.doc`, `.xls`, `.ppt`

- **Archives and compressed formats:** `.zip`, `.tar`, `.7z`, `.rar`, `.gz`, `.tgz`

- **Anything over the size limit:** a skill can hold up to 100 MB of files in total. If a Gem's files exceed that, Google says it automatically removes the largest files first until the skill is under the limit — which may not be the files you would have chosen to drop.

Text files, PDFs, and images can be uploaded to skills today, according to Google. Everything else is safest downloaded now and converted later if you want it in the skill: save legacy Office files as `.docx`/`.xlsx`/`.pptx` or PDF, unzip archives and keep the individual files, and keep a transcript or notes for audio and video you still want Gemini to read.

Gems shared with you are a special case: after the transition they appear on your Skills page under “All” as inactive, with a notification to review and accept them. If someone shared a Gem you depend on, ask them to confirm their copy is saved too — you cannot rescue their knowledge files for them.

## The rescue, Gem by Gem

- On a computer, go to [gemini.google.com](https://gemini.google.com), signed in to the account that owns your Gems. Open the sidebar and select **Gems** (click **More** first if Gems is not listed).

- Next to a Gem, click **Edit** to open its details. Gems are read-only, but you can still view them until your account's removal date above.

- **Copy the words.** Copy the Gem's name, description, and full instructions into a plain text or Markdown file in a folder you control — one file per Gem, named after the Gem. This is the part that lets you rebuild it anywhere: as a skill, in another assistant, or by hand in a prompt.

- **Download the knowledge files.** Under **Knowledge**, open each file and download it into the same folder. There is no bulk download; Google says manual file transition means downloading files individually. Download *all* of them, not just the unsupported types — your own copy is the only one whose contents you can verify.

- Repeat for every Gem, including ones you have not opened in months. The obscure Gem with the one irreplaceable file is exactly the one this deadline bites.

- **Check the skill.** In the Gemini sidebar, open **Customize → Skills** (or **More** first if Customize is hidden) and compare each converted skill against your saved copy — instructions and files, side by side. Google itself recommends opening the Gem and the new skill side by side to find files that did not transfer. Do this while the Gem is still there to compare against; if it is already gone, compare the skill against the copy you saved.

Want the skill sooner, or want to fix what the conversion dropped? Google's manual route is: in Gemini, open **Customize → Skills → Create manually**, paste the name, description, and instructions you copied, and click **Create**. To add files, download the skill, put your (supported, under-100-MB) files with it, and upload it back as a replacement skill. The exact clicks are in Google's help page linked below; the copy you saved in step 3 is what makes any of this possible after your Gems are gone.

## And your conversations?

Gems going away is about the assistants you built, not your chat history — but it is a good reminder of the general rule: anything that only lives inside someone else's product can be changed, moved, or removed on their schedule. The free route covers your history without paying anyone: Google Takeout (My Activity → Gemini Apps) for your old Gemini chats, our [free converter script](https://keepsake-backup.github.io/takeout-to-markdown.py) to turn that into Markdown, and free Keepsake syncing the last 7 days whenever you click Sync. Step by step: [Back up your AI chats for free](https://keepsake-backup.github.io/free-backup-guide.html).

One extra snapshot worth requesting while you are at it: in Takeout, the separate “Gemini” entry (not “Gemini Apps” under My Activity) covers Gems and Scheduled Actions. Request it as a second copy — but treat it as a bonus, not the rescue: Google does not promise it contains your knowledge files, which is why the manual download above is the step that counts.

If clicking Sync weekly sounds like exactly the kind of remembering that fails, that is what paid Keepsake is for: scheduled auto-sync while Chrome is open, full-history backfill, and attachment downloads into your folder, $29 founding lifetime (regular $39). Convenience only — the Gem rescue above and the free route need no purchase, and no purchase substitutes for them.

[Download Keepsake for Chrome — free](https://github.com/keepsake-backup/keepsake-backup.github.io/releases/download/v0.5.86/keepsake-v0.5.86.zip) [The free backup route](https://keepsake-backup.github.io/free-backup-guide.html) [Get a founding lifetime license — $29 by card or crypto, then $39](https://www.getly.store/product/keepsake-lifetime-license)

## Sources

Facts above are from Google's Gemini Apps Help page [“About the transition from Gems to skills”](https://support.google.com/gemini/answer/18560919?hl=en), checked December 11, 2026: the November 17, 2026 read-only date and December 17, 2026 removal for personal accounts (18+), March 2027 for Workspace business/enterprise/non-profit, June 2027 for Workspace education, automatic recreation as skills with supported files and sharing permissions, the 100 MB skill file limit with largest files removed first, the unsupported types (GitHub, audio, video, legacy `.doc`/`.xls`/`.ppt`, and `.zip`/`.tar`/`.7z`/`.rar`/`.gz`/`.tgz` archives), individual download of knowledge files, and skills not yet working with Canvas, Deep Research, and most default Gem tools. Dates and features can change; Google's page is the authority, and if your account shows a different date, plan for the earlier one.

[Home](https://keepsake-backup.github.io/index.html) · [Backup guide](https://keepsake-backup.github.io/backup-gemini-chat-history.html) · [Free backup guide](https://keepsake-backup.github.io/free-backup-guide.html) · [FAQ](https://keepsake-backup.github.io/faq.html) · [Privacy](https://keepsake-backup.github.io/privacy.html) · [License terms](https://keepsake-backup.github.io/terms.html)

Keepsake is an independent tool for backing up your own chats. It is not affiliated with, endorsed by, or sponsored by Google. Gemini is a trademark of Google LLC.
