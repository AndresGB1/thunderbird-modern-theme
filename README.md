# Modern theme for Thunderbird

A minimalist, rounded theme for [Thunderbird](https://www.thunderbird.net), inspired by modern
webmail clients: a clean message list, pill-shaped search, colored tags, airier message headers,
modern tabs and a box-free compose window.

*[Leer en español](README.es.md)*

Not affiliated with Mozilla, MZLA (Thunderbird) or Google.

![Thunderbird on macOS with the theme: inbox grouped by date and a conversation with attachments](capturas/mac.jpg)

| Quick reply with format and attach buttons | Compose window as a Gmail-style card |
| --- | --- |
| ![Quick reply](capturas/2-respuesta-rapida.jpg) | ![Compose window as a card over the main window](capturas/3-ventana-de-redaccion.jpg) |

*Screenshots use a demo profile with made-up names and addresses
([`demo/crear_perfil_demo.py`](demo/crear_perfil_demo.py)), on a Thunderbird in Spanish.*

## What it changes

**Theme (`userChrome.css`, `userContent.css`)**
- Message list, sidebar and search box with rounded corners and soft colors. The list and the open message form
  one white card with rounded top corners, set apart from the sidebar.
- macOS-style search box at the top: magnifier on the left, neutral gray, the system accent color when focused, and
  the ⌘K shortcut as a small chip.
- Quick filter buttons and the left bar (Mail, Contacts, Calendar, Tasks, Chat, Settings) with colorful two-tone icons
  ([Phosphor](https://phosphoricons.com), duotone), and no gray toggle bars (also on the list's "Quick Filter" button).
- Pill-shaped "New message" button, gray folder icons and colored tags.
- Star on the left of each message, next to a Gmail-style importance marker (outlined; yellow when the add-on
  below finds the message important, and clickable to mark or unmark it).
- Message header with a round avatar and more spacing.
- In each row of the list, the subject lines up with the sender (Thunderbird starts it a few pixels further right).
- Tip, as in the screenshot: hide the bottom status bar with *View → Toolbars → Status Bar*, and use two-line
  cards (the list's display options button, *Cards view*).
- Date groups in the message list ("TODAY", "YESTERDAY", "LAST 7 DAYS"…) as small headings, if you turn on
  Thunderbird's grouped view: *View → Sort by → Grouped by Sort* (and *View → Threads → Expand All Threads* to
  open the groups). In that view Thunderbird lists each message on its own row instead of grouping threads;
  *View → Sort by → Threaded* goes back.
- Reply quotes (Gmail, Outlook, Apple Mail) shown with a blue bar on the left instead of heavy blocks.
- Modern tabs and address bar for web tabs.
- Compose window like Gmail's "New message" card: a blue-gray title band, borderless fields with a thin gray line across
  the whole row (labels on the left, "Cc Bcc" on the right of the "To" row) and addresses as pills. The tools are at
  the bottom, as in Gmail: the rounded gray formatting bar under the text, and below it the blue pill "Send" button
  with "Attach" right next to it. The "Encrypt" button is hidden (without an OpenPGP key it only shows a crossed-out
  lock; if you encrypt your email, delete that rule in `userChrome.css`).
  When replying to a plain-text email, the previous message shows in the normal font instead of a typewriter one.
  Attachments in the compose window as rounded cards (with an **X** to remove each one, if the compose add-on below is
  installed), and "1 attachment · 36 kB" in plain gray instead of a blue pill.
- No Thunderbird start page in the reading pane (it stays blank when no message is open).

**Optional patch for Thunderbird Conversations (`conversations/`)**
- Webmail-style quick reply: the previous message is hidden behind a **•••** button (so it can't be deleted by accident) and is added only when sending.
- **A** (formatting) and **📎** (attach) buttons in the quick reply: they open Thunderbird's full reply window with what you already typed and the files attached. You can also drop files onto it.
- Attachments as compact chips with colored icons by file type (PDF, Word, Excel, images, Illustrator…).
- More spacing inside each message, and each email shows at its full height right away: no longer cut off with a
  scrollbar inside, nor growing in steps while it loads (also invoices whose HTML asks for 100% height).
- Gmail-style conversation header in two rows: the action buttons on top (archive, junk, delete, read/unread,
  collapse) and, below, a large subject with the conversation's tags next to it and the print and open-in-new
  buttons on the right. Same colorful Phosphor icons in round buttons; the junk button uses an alert sign instead
  of a flame.
- Emails wider than the reading pane (invoices, newsletters) shrink to fit instead of being cut off on the right.
- Webmail-style open message, without a box around it (the reading pane is already a card): sender and address on
  the first line, "to me" (names only, no addresses) on the second, plain-text emails in the normal font instead of
  a typewriter one, text aligned with the attachments, and no empty gap under short emails.
- Tags as small chips next to the subject, as in Gmail (change them from the message list); Gmail's "Importante"
  tag gets Gmail's yellow arrow.
- Collapsed messages in a thread as compact webmail-style rows: small avatar, name, the start of the text and the
  date, without tags or the email address, each in its own card, closer together.
- The open message's buttons (reply, reply all, forward, details, more, the paperclip) with the same colorful
  Phosphor icons, in round buttons.
- Under the conversation, "Reply", "Reply all" and "Forward" pill buttons as in Gmail, without the small icons above
  them that did the same; long subjects at the top limited to two lines (full subject on hover). The "Forward
  this conversation – Print this conversation" links at the end are gone: printing is the printer button at the top.

**Optional add-on: Gmail importance marker (`importante-gmail/`)**
- The importance marker next to the star turns yellow on Inbox messages that Gmail marks as important, kept in
  sync every few minutes.
- Click the marker to mark or unmark a message as important in Gmail.

**Optional add-on: compose like Gmail (`cita-gmail/`)**
- The compose window opens like Gmail's card: at the bottom right of the main window, on top of it (it is still a
  separate window that you can move or resize; Thunderbird can't compose inside the main window).
- When you reply in the full compose window, the previous message is hidden behind a **•••** button, as in Gmail.
  Click it to show or hide it. It is still sent in full.
- Each attachment in the compose window gets an **X** to remove it.
- The sender shows once: without the account name repeated in gray italics next to it.

## Requirements

- Thunderbird 161 or 162 (tested on 162 on macOS). A very different version may change the interface and some details would stop applying.
- macOS or Linux for the scripts. On Windows you can install by hand (see below).
- Python 3, only for the optional steps (folder colors and the Conversations patch).

The scripts print their messages in Spanish, and the comments in the CSS are in Spanish too.

## Installation

1. Download this repository (**Code → Download ZIP**, or `git clone`).
2. In a terminal, inside the folder:

   ```bash
   ./instalar.sh
   ```

3. Close and reopen Thunderbird.

The script finds your Thunderbird profile by itself. If you have several, say which one:
`TB_PERFIL=/path/to/profile ./instalar.sh`.

**Manual install (or Windows):** in Thunderbird, open *Help → Troubleshooting Information →
Profile Folder*. Inside it, create a `chrome` folder and copy `userChrome.css` and `userContent.css`
there; copy `user.js` into the profile folder. Restart Thunderbird.

### Folder colors (optional)

1. Copy `colores.ejemplo.json` to `colores.json` and put in your account and your folders with their colors.
2. Close Thunderbird and run `python3 colores.py`.

### Thunderbird Conversations patch (optional)

1. Install [Thunderbird Conversations](https://addons.thunderbird.net/thunderbird/addon/gmail-conversation-view/) from the add-ons site.
2. Close Thunderbird and run:

   ```bash
   python3 conversations/parchar.py
   ```

3. Open Thunderbird. If the conversation view doesn't show up, close it and open it once more.

The script keeps a copy of the original add-on in `conversations/original/` and changes the copy
installed in your profile: it removes the maximum version limit (so it works on Thunderbird 162)
and adds the `compose` permission (for the **A** and **📎** buttons). Thunderbird accepts unsigned
add-ons, so the modified copy works.

- To go back to the original: `python3 conversations/parchar.py quitar` (with Thunderbird closed).
- If Conversations updates itself from the add-ons site, the patch is lost: run `parchar.py` again.
- It is made for Conversations 4.3.18. If a new version changes the code, the script warns you and
  changes nothing.

### Gmail importance marker (optional)

Gmail's "Important" is a label that Thunderbird shows as the `[Gmail]/Important` folder, so the Inbox list cannot
tell which messages are important. This small add-on checks which Inbox messages are also in that folder (by
Message-ID) and gives them a Thunderbird tag, *Importante*, which the theme shows by turning the marker next to the star yellow. When Gmail stops marking a message as important, the tag is removed. It runs when Thunderbird starts, when
mail arrives, when the Important folder changes and every 2 minutes.

Clicking the marker of an Inbox message marks it as important in Gmail by copying it to the Important folder (in
Gmail folders are labels, so this adds the label). Clicking again deletes that copy, which in Gmail only removes
the label: the message stays in the Inbox. To catch the click, the add-on includes a small *experiment*
(`experimento/`, privileged code), so Thunderbird says it has full access.

```bash
cd importante-gmail && zip -X ../importante-gmail.xpi manifest.json background.js experimento/*
```

Then in Thunderbird: *Tools → Add-ons and Themes → ⚙ → Install Add-on From File…* and pick `importante-gmail.xpi`.

- Gmail stores Thunderbird tags as hidden IMAP keywords: they don't show up as labels in Gmail's web interface.
- Thunderbird ships its own red *Importante* tag (*Important* in English) and does not allow two tags with the same
  name. While that tag exists, the add-on names its tag *Importante en Gmail*. To get just *Importante*, delete the
  red one in *Settings → General → Tags*; the add-on renames its own on the next check.
- The folder is found by its name in Gmail's language (Important, Importantes, Wichtig…) under `[Gmail]` or
  `[Google Mail]`.

### Compose like Gmail (optional)

When a compose window opens (new message, reply or forward), the add-on places it at the bottom right of the main
window, flush with its bottom edge and 16px from its right edge, 740×640 (the narrowest size where Thunderbird's
formatting bar fits). If other compose windows are open, the new one goes to their left, like Gmail's cards.

The quick reply in Conversations already hides the previous message behind **•••**; this small add-on does the
same in Thunderbird's full compose window (*Reply* from the toolbar, or opening the reply in its own window).
Everything inside the compose editor is sent, so the add-on adds nothing to the email: the **•••** button is drawn
with CSS on the "On … wrote:" line, and hiding the quote is a style sheet the add-on adds and removes from outside
the document. The previous message is always sent in full, whether you opened it or not. While the quote is folded,
the cursor can't end up inside the hidden part (arrow keys or a click below put it back at the end of your text).

```bash
cd cita-gmail && zip -X ../cita-gmail.xpi manifest.json background.js cita.js experimento/*
```

Then in Thunderbird: *Tools → Add-ons and Themes → ⚙ → Install Add-on From File…* and pick `cita-gmail.xpi`.
Thunderbird asks for permission to read and change messages while you write them: that is what it needs to fold
the quote. Thunderbird also says it has full access: the **X** on attachments needs an Experiment API (a small
privileged script, `experimento/`), because normal add-ons can't add buttons to the compose window. It only adds
the X to each attachment card and, when you click it, removes that attachment with Thunderbird's own
"Remove attachment" function.

- It only folds replies written in HTML (the default). Plain-text replies and forwarded messages are left as they are.

## Moving your setup to another computer

The simplest way is to copy the whole Thunderbird profile: that brings over the account,
passwords, settings, the theme, folder colors, pane layout and add-ons (including the patched
Conversations). You don't need to install anything from this repository again.

**On your current computer** (with Thunderbird closed):

```bash
./llevar.sh
```

It leaves a `Thunderbird-perfil-YYYY-MM-DD.zip` file in Documents, with the profile in a `perfil/`
folder and an installer for Macs. It doesn't include the local copy of IMAP mail (it's large and
downloads again from the server by itself), so it's usually small.

> The .zip holds your passwords and access to your mail: move it with a USB drive or a private
> folder, don't share it, and delete it when you're done.

**On another Mac:** unzip the file (double-click it) and, in the folder that comes out,
double-click **Instalar en este Mac.command**. Nothing else is needed:

- it downloads and installs the latest Thunderbird from mozilla.org if it isn't installed;
- it copies the profile to `~/Library/Thunderbird` and sets it as the one Thunderbird opens
  (earlier `profiles.ini` and `installs.ini` are kept as `.antes-DATE` backups);
- if the .zip carries a custom app icon (`icono/*.icns`, see `llevar.sh`), it applies it;
- it opens Thunderbird.

If macOS won't open the installer (it happens when the .zip came through AirDrop or a download),
run it from Terminal: `bash "Instalar en este Mac.command"`.

**On Windows or Linux:**

1. Install Thunderbird, open it and close the account wizard without creating anything.
2. Unzip the file and move its `perfil` folder somewhere you won't move it from (for example
   `Documents/Thunderbird-profile`).
3. In Thunderbird: *Help → Troubleshooting Information*, and on that page open **about:profiles**
   (the "Profiles" link).
4. **Create a New Profile → Next →** give it a name, click **Choose Folder…**, pick the folder from
   step 2 and click **Finish**.
5. On the new profile click **Set as default profile**, then **Restart normally…**

Either way, Thunderbird opens with everything as before and starts downloading mail. If it asks
for your password or to sign in with Google, do it once. Then delete the .zip and the unzipped
folder.

On Windows, to *create* the .zip without the script: *Help → Troubleshooting Information → Profile
Folder → Open Folder*, close Thunderbird and compress that folder (you can leave out `ImapMail` and
`cache2`).

## Removing the theme

```bash
./instalar.sh quitar
```

Then restart Thunderbird. To customize something, edit `userChrome.css` and restart Thunderbird.

## License

- The theme, scripts and icons: [MIT](LICENSE).
- The `conversations/` folder modifies Thunderbird Conversations, which is distributed under the
  [Mozilla Public License 2.0](https://mozilla.org/MPL/2.0/); that patch is offered under the same
  license (see `conversations/LICENSE`).
- The icons in `iconos-phosphor/` come from [Phosphor](https://phosphoricons.com) (MIT license); see
  `iconos-phosphor/LICENSE`.
