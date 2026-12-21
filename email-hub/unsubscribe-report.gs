/**
 * Email Hub: unsubscribe helper (Google Apps Script)
 *
 * Scans recent bulk mail in your Gmail, ranks senders by how much they send
 * and how much of it you never open, and writes a Google Sheet with a
 * one-click unsubscribe link for each.
 *
 * It only READS mail. It never sends, deletes, or unsubscribes on its own.
 *
 * Setup (about 2 minutes):
 *   1. Go to script.google.com -> New project.
 *   2. Paste this whole file over the placeholder code and save.
 *   3. Pick buildUnsubscribeReport in the function menu -> Run.
 *   4. Approve the Gmail + Sheets permissions (it's your own script).
 *   5. Open the sheet link printed in the Execution log (it is also in Drive).
 */

const DAYS_BACK = 90;      // how far back to look
const MAX_THREADS = 1500;  // keeps the run under Apps Script's 6-minute limit
const PAGE = 100;

function buildUnsubscribeReport() {
  const query = `newer_than:${DAYS_BACK}d -in:sent -in:chats ` +
                `(unsubscribe OR category:promotions OR category:social OR label:Newsletters)`;
  const senders = {};

  for (let start = 0; start < MAX_THREADS; start += PAGE) {
    const threads = GmailApp.search(query, start, PAGE);
    if (!threads.length) break;
    GmailApp.getMessagesForThreads(threads).forEach(messages => {
      messages.forEach(msg => tally_(senders, msg));
    });
  }

  const rows = Object.keys(senders).map(email => {
    const s = senders[email];
    const unreadPct = s.count ? Math.round((s.unread / s.count) * 100) : 0;
    // Noise score: volume weighted by how much of it goes unread.
    const score = Math.round(s.count * (0.25 + 0.75 * (s.unread / s.count)));
    return [
      score, s.name, email, s.count, s.unread, unreadPct / 100,
      s.lastSubject, s.lastDate,
      s.unsub ? `=HYPERLINK("${s.unsub.replace(/"/g, '%22')}","Unsubscribe")` : 'No link: use Gmail "Unsubscribe" or block',
      `=HYPERLINK("https://mail.google.com/mail/u/0/#search/${encodeURIComponent('from:' + email)}","Open in Gmail")`,
    ];
  }).sort((a, b) => b[0] - a[0]);

  const stamp = Utilities.formatDate(new Date(), Session.getScriptTimeZone(), 'yyyy-MM-dd');
  const ss = SpreadsheetApp.create(`Email Hub: unsubscribe report ${stamp}`);
  const sheet = ss.getActiveSheet();
  const header = ['Noise score', 'Sender', 'Address', `Emails (${DAYS_BACK}d)`, 'Unread',
                  'Unread %', 'Latest subject', 'Latest date', 'Unsubscribe', 'Gmail'];
  sheet.getRange(1, 1, 1, header.length).setValues([header]).setFontWeight('bold');
  if (rows.length) {
    sheet.getRange(2, 1, rows.length, header.length).setValues(rows);
    sheet.getRange(2, 6, rows.length, 1).setNumberFormat('0%');
    sheet.getRange(2, 8, rows.length, 1).setNumberFormat('yyyy-mm-dd');
  }
  sheet.setFrozenRows(1);
  sheet.autoResizeColumns(1, header.length);
  sheet.setColumnWidth(7, 320);

  Logger.log(`Scanned ${Object.keys(senders).length} senders. Report: ${ss.getUrl()}`);
}

function tally_(senders, msg) {
  const from = msg.getFrom();
  const match = from.match(/<([^>]+)>/);
  const email = (match ? match[1] : from).trim().toLowerCase();
  const s = senders[email] || (senders[email] = {
    name: from.replace(/<[^>]+>/, '').replace(/"/g, '').trim() || email,
    count: 0, unread: 0, lastDate: null, lastSubject: '', unsub: '',
  });
  s.count++;
  if (msg.isUnread()) s.unread++;
  const date = msg.getDate();
  if (!s.lastDate || date > s.lastDate) {
    s.lastDate = date;
    s.lastSubject = msg.getSubject();
  }
  if (!s.unsub) s.unsub = pickUnsubscribeLink_(msg.getHeader('List-Unsubscribe'));
}

/** Prefer a web link over mailto: from a List-Unsubscribe header. */
function pickUnsubscribeLink_(header) {
  if (!header) return '';
  const links = (header.match(/<([^>]+)>/g) || []).map(l => l.slice(1, -1).trim());
  return links.find(l => /^https?:/i.test(l)) || links.find(l => /^mailto:/i.test(l)) || '';
}
