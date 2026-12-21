# Email Hub

All your inboxes in one place: **Gmail is the hub**. Your Outlook, Yahoo and iCloud
accounts forward into it, and a set of filters sorts everything so that mail from
real people comes first and bulk mail stays out of the way.

| File | What it is |
| --- | --- |
| `index.html` | **Start here.** Add your email accounts, get forwarding steps for each one, pick filters and download your personal filter file |
| `gmail-filters.xml` | The 9 default filters (priority triage and auto-categories), for importing without the page |
| `unsubscribe-report.gs` | Google Apps Script that ranks your noisiest senders and lists their unsubscribe links in a Google Sheet |

**Easiest path:** open `index.html` in your browser (or the hosted copy on Claude) and follow it
from top to bottom. It saves your account list so you can add more addresses later, and it only
ever stores addresses, never passwords. The sections below describe the same steps.

Setup takes about 20 minutes, in this order.

---

## 1. Forward every account into Gmail

Use automatic forwarding. Google has been retiring Gmail's own "Check mail from
other accounts" (POP) import and Gmailify, and recommends forwarding as the replacement.

**Outlook.com / Hotmail / Live**
1. outlook.com → ⚙ Settings → **Mail → Forwarding**.
2. Turn on **Enable forwarding** and enter your Gmail address.
3. Tick **Keep a copy of forwarded messages** (a safety net), then **Save**.

**iCloud Mail** (free)
1. icloud.com/mail → ⚙ → **Settings → Forwarding** (called "Mail Forwarding" on some versions).
2. Tick **Forward my email to**, enter your Gmail address and save. Leave
   "Delete messages after forwarding" off until you trust the setup.

**Yahoo Mail**
- Yahoo only offers automatic forwarding with **Yahoo Mail Plus**: ⚙ → More Settings →
  **Mailboxes** → your Yahoo account → **Forwarding**, then confirm the link Yahoo emails you.
- Free option: add the Yahoo account in the **Gmail mobile app** (Settings → Add account →
  Yahoo), which reads it over IMAP. It shows up in the app, but these Gmail filters won't sort it.

**Another Gmail or Google Workspace account**
1. In *that* account: Settings → **Forwarding and POP/IMAP → Add a forwarding address**.
2. Enter the confirmation code Google sends to your main Gmail.
3. Choose **Forward a copy of incoming mail to …** and keep Gmail's copy.

> **Replying from your other addresses.** Recent reporting says Gmail also plans to drop
> "Send mail as" for non-Google addresses (Outlook, Yahoo and so on) around January 2027.
> Before then you can still add them under Settings → **Accounts → Send mail as**.
> Afterwards, reply from that provider's own app or website, or from the Gmail mobile app
> once that account is added there. Check Google's page before you rely on a date:
> support.google.com/mail/answer/16604719

## 2. Import the filters

1. Gmail → ⚙ → **See all settings → Filters and Blocked Addresses**.
2. At the bottom, click **Import filters**, choose `gmail-filters.xml`, then click **Open file**.
3. Tick the filters you want. Tick **Apply new filters to existing email** to sort your old
   mail too. Click **Create filters**. If Gmail doesn't create a label on its own, add it
   yourself under Settings → Labels.

What each filter does:

| Label | Catches | Effect |
| --- | --- | --- |
| **Priority** | Mail with no unsubscribe footer, not from a noreply-style sender and not in a Promotions, Social, Updates or Forums tab | Marked important, never spam |
| **Security** | Verification codes, sign-in alerts, password resets, 2-step messages | Marked important, never spam |
| **Career** | Applicant-tracking systems (Greenhouse, Lever, Workday and others), Handshake, Indeed, LinkedIn job mail, "interview" and "your application" subjects | Never spam |
| **School** | Anything from a `.edu` address | Labelled |
| **Receipts** | Orders, invoices, payments, shipping | Never important |
| **Travel** | Airlines, hotels, Airbnb, Uber and Lyft, itineraries and boarding passes | Labelled |
| **Social** | Social networks | **Skips the inbox** |
| **Newsletters** | Promotions and anything with an unsubscribe footer, except receipts, codes and job mail | **Skips the inbox** |
| **Notifications** | Automated noreply mail that isn't marketing | Never important |

Only **Social** and **Newsletters** take mail out of your inbox. That mail is still
under its label whenever you want it.

**Tag mail by account.** Forwarded mail keeps its original `To:` address, so the page
adds one filter per account that labels its mail `Accounts/<name>`. Add your addresses in
`index.html` and download `my-filters.xml` instead of using the default file. Files named
`my-*.xml` are git-ignored, so your addresses never end up in this repo.

## 3. Make Priority the top of your inbox

Gmail → ⚙ → **See all settings → Inbox**:
- **Inbox type:** Priority Inbox.
- **Section 1:** Options → *More options* → **Show all from label → Priority**.
- **Section 2:** Important and unread. **Section 3:** Starred. **Section 4:** Everything else.

Click **Save changes**. The top of your inbox now shows only mail from real people.

## 4. Unsubscribe from the noise

**Quick option:** Gmail has a built-in **Manage subscriptions** page (left sidebar, under
*More*). It lists your bulk senders, each with an unsubscribe button.

**Deeper option:** run `unsubscribe-report.gs`:
1. Go to script.google.com → **New project**, paste in the file and save.
2. Choose `buildUnsubscribeReport` from the function menu → **Run**, then approve access.
3. Open the sheet link in the Execution log. Senders are ranked by a *noise score*,
   which is how much a sender sends, weighted by how much of it you leave unread. Each
   row has an unsubscribe link and an "Open in Gmail" link.

The script only reads your mail. It never sends, deletes or unsubscribes on its own.
Re-run it every few months.

## Customising

Turn filters on or off, or keep Social and Newsletters in your inbox, with the switches in
`index.html`. To change what a filter matches, for example to add a sender domain to Career,
edit the `FILTERS` list in the page's script, then download and import the new file. Before you import an updated
version, delete the old Email Hub filters in Gmail so you don't get duplicates.
