#!/usr/bin/env python3
"""Generate an importable Gmail filters file for the Email Hub setup.

Usage:
  python3 make_filters.py                       # writes gmail-filters.xml
  python3 make_filters.py --account Outlook=me@outlook.com \
                          --account Yahoo=me@yahoo.com \
                          --account iCloud=me@icloud.com -o my-filters.xml

Each --account adds a filter that tags mail forwarded from that address with
"Accounts/<Name>". Keep files containing your own addresses out of git.

Import in Gmail: Settings -> See all settings -> Filters and Blocked Addresses
-> Import filters -> choose the file -> Open file -> tick the filters you want
-> Create filters (optionally tick "Apply new filters to existing email").
"""
import argparse
from xml.sax.saxutils import quoteattr

# Words that mark mail as transactional rather than marketing, so receipts,
# codes, and job mail are never swept into Newsletters just for having an
# "unsubscribe" footer.
TRANSACTIONAL = ('receipt OR order OR invoice OR payment OR shipped OR delivery OR '
                 'verification OR verify OR "security alert" OR password OR '
                 'interview OR application OR reservation OR itinerary OR "boarding pass"')

BULK_SENDERS = ('noreply OR no-reply OR donotreply OR do-not-reply OR notifications OR '
                'notification OR newsletter OR news OR marketing OR mailer OR updates OR info')

FILTERS = [
    # ---- Priority triage: real people first --------------------------------
    dict(name='Priority: personal mail from real people',
         hasTheWord=f'-unsubscribe -category:promotions -category:social -category:updates '
                    f'-category:forums -from:({BULK_SENDERS})',
         label='Priority', shouldMarkAsImportant=True, shouldNeverSpam=True),
    dict(name='Security: codes, sign-in alerts, password resets',
         hasTheWord='subject:("verification code" OR "security alert" OR "sign-in" OR '
                    '"new login" OR "password reset" OR "reset your password" OR '
                    '"2-step" OR "two-factor" OR "one-time" OR passcode)',
         label='Security', shouldMarkAsImportant=True, shouldNeverSpam=True),

    # ---- Auto-categories ----------------------------------------------------
    dict(name='Career: applications, interviews, recruiters',
         hasTheWord='from:(greenhouse.io OR lever.co OR myworkdayjobs.com OR workday.com OR '
                    'ashbyhq.com OR smartrecruiters.com OR icims.com OR joinhandshake.com OR '
                    'indeed.com OR jobs-noreply@linkedin.com OR wellfound.com) OR '
                    'subject:("your application" OR interview OR "offer letter" OR recruiter)',
         label='Career', shouldNeverSpam=True),
    dict(name='School: anything from .edu addresses',
         hasTheWord='from:edu',
         label='School'),
    dict(name='Receipts: orders, invoices, payments',
         hasTheWord='category:purchases OR subject:(receipt OR "order confirmation" OR '
                    '"your order" OR invoice OR "payment received" OR "payment confirmation" OR '
                    '"order #" OR "has shipped" OR "out for delivery")',
         label='Receipts', shouldNeverMarkAsImportant=True),
    dict(name='Travel: flights, stays, rides',
         hasTheWord='category:reservations OR from:(delta.com OR united.com OR southwest.com OR '
                    'aa.com OR alaskaair.com OR jetblue.com OR airbnb.com OR booking.com OR '
                    'expedia.com OR hotels.com OR marriott.com OR hilton.com OR uber.com OR lyft.com) OR '
                    'subject:(itinerary OR "boarding pass" OR "flight confirmation" OR "check-in")',
         label='Travel'),
    dict(name='Social: social networks (skips inbox)',
         hasTheWord='category:social OR from:(facebookmail.com OR instagram.com OR x.com OR '
                    'twitter.com OR tiktok.com OR redditmail.com OR discord.com OR snapchat.com OR '
                    'pinterest.com OR linkedin.com) -from:jobs-noreply@linkedin.com',
         label='Social', shouldArchive=True, shouldNeverMarkAsImportant=True),
    dict(name='Newsletters: marketing and bulk mail (skips inbox)',
         hasTheWord=f'(unsubscribe OR category:promotions) -category:purchases '
                    f'-category:reservations -from:edu -subject:({TRANSACTIONAL})',
         label='Newsletters', shouldArchive=True, shouldNeverMarkAsImportant=True),
    dict(name='Notifications: automated updates that are not marketing',
         hasTheWord=f'from:({BULK_SENDERS}) -unsubscribe -category:promotions -category:social '
                    f'-subject:({TRANSACTIONAL})',
         label='Notifications', shouldNeverMarkAsImportant=True),
]

BOOL_PROPS = ('shouldArchive', 'shouldMarkAsImportant', 'shouldNeverMarkAsImportant',
              'shouldNeverSpam', 'shouldStar', 'shouldAlwaysMarkAsRead')


def entry(f):
    props = [('hasTheWord', f['hasTheWord'])] if 'hasTheWord' in f else []
    props += [(k, f[k]) for k in ('from', 'to', 'subject') if k in f]
    props.append(('label', f['label']))
    props += [(k, 'true') for k in BOOL_PROPS if f.get(k)]
    lines = [f"  <!-- {f['name']} -->", '  <entry>', "    <category term='filter'></category>",
             '    <title>Mail Filter</title>', '    <content></content>']
    lines += [f"    <apps:property name='{k}' value={quoteattr(v)}/>" for k, v in props]
    lines.append('  </entry>')
    return '\n'.join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--account', action='append', default=[], metavar='NAME=ADDRESS',
                    help='tag mail sent to ADDRESS with Accounts/NAME (repeatable)')
    ap.add_argument('-o', '--output', default='gmail-filters.xml')
    args = ap.parse_args()

    filters = list(FILTERS)
    for spec in args.account:
        name, _, addr = spec.partition('=')
        if not name or '@' not in addr:
            ap.error(f'--account must look like Outlook=me@outlook.com, got {spec!r}')
        filters.append(dict(name=f'Accounts: mail forwarded from {name}',
                            to=addr.strip(), label=f'Accounts/{name.strip()}'))

    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           "<feed xmlns='http://www.w3.org/2005/Atom' xmlns:apps='http://schemas.google.com/apps/2006'>",
           '  <title>Mail Filters</title>']
    xml += [entry(f) for f in filters]
    xml.append('</feed>\n')
    with open(args.output, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(xml))
    print(f'Wrote {len(filters)} filters to {args.output}')


if __name__ == '__main__':
    main()
