"""Write a Markdown forecast-window check to stdout from a local observation file."""
import argparse
import csv
from collections import defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path
import re

AREAS = ('AECI', 'DUK', 'CPLE', 'CPLW', 'CISO', 'PJM')
COLUMNS = ['area', 'period_utc', 'demand', 'forecast']
SAMPLE = Path(__file__).with_name('example.csv')
ARCHIVE = 'https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/blob/'
SAMPLE_URL = ARCHIVE + 'd8f67ba7f9daee83bb854f685e7570d3d0c237b7/days/2027-01-01-53099539756-1.csv'

def read_days(handle):
    """Fail closed on unassignable rows. Restrict results to the two latest observed UTC dates."""
    rows = csv.reader(handle, strict=True)
    if next(rows, []) != COLUMNS:
        raise ValueError('Unexpected columns')
    groups = defaultdict(list)
    dates = set()
    for row in rows:
        if not row:
            continue
        if len(row) != 4:
            raise ValueError('Unexpected field count')
        area, stamp, demand, forecast = row
        if area not in AREAS:
            continue
        if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T(?:[01][0-9]|2[0-3])', stamp):
            raise ValueError('Invalid UTC hour')
        day = date.fromisoformat(stamp[:10]).isoformat()
        dates.add(day)
        groups[area,day].append((int(stamp[-2:]), demand, forecast))
    return [(a,t,groups[a,t]) for t in sorted(dates, reverse=True)[:2] for a in AREAS]

def evaluate(rows):
    hours = {h for h,_,_ in rows}
    if len(hours) != len(rows):
        return 'Hold · duplicate hour'
    if hours != set(range(24)):
        return f'Hold · {len(hours)}/24 hours'
    ordered = sorted(rows)
    text = [value for _,d,f in ordered for value in (d,f)]
    if not all(re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,9})?', s) for s in text):
        return 'Hold · invalid MW'
    values = list(map(Decimal, text))
    if min(values) <= 0:
        return 'Hold · invalid MW'
    d, f = values[::2], values[1::2]
    peak = max(f)
    if f.count(peak) != 1 or d.count(max(d)) != 1:
        return 'Hold · tied peak'
    h = f.index(peak)
    fixed = d[h]-peak
    window = max(d[max(0,h-1):h+2])-peak
    full = max(d)-peak
    if fixed < 0 < full:
        status = 'Caught in ±1' if window > 0 else 'Outside ±1'
    else:
        status = 'No strict reversal'
    return h, peak, fixed, window, full, status

def number(value, signed=False):
    return ('+' if signed and value > 0 else '') + format(value.normalize(), ',f')

def report(handle, source=None):
    if source and not re.fullmatch(re.escape(ARCHIVE) +
            r'(?:main|[0-9a-f]{40})/days/[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]+-[0-9]+\.csv', source):
        raise ValueError('Unexpected source URL')
    groups = read_days(handle)
    out = ['## Forecast peak window · UTC hour endings', '',
           'Each UTC date groups hour endings 00 through 23. These boundaries differ from the balancing authority’s local reporting day.',
           '', 'F is the highest forecast in MW. The three gaps subtract F from demand at its forecast peak hour, the maximum within one hour on either side, and the maximum for that UTC date. The window stops at the date boundary.',
           '', 'A strict reversal requires a negative fixed gap and a positive daily gap. The ±1 window catches it only when its gap is positive.', '']
    if groups:
        out.extend(['| Area | UTC date | HE | F (MW) | Fixed | ±1 | Day | Result |',
                    '| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |'])
        for area, day, observations in groups:
            result = evaluate(observations)
            if isinstance(result, str):
                cells = ['—']*5+[result]
            else:
                h, peak, fixed, window, full, status = result
                cells = [f'{h:02d}', number(peak), number(fixed, True), number(window, True), number(full, True), status]
            out.append('| '+' | '.join([area,day]+cells)+' |')
    else:
        out.append('Hold · no observations for the six selected areas.')
    out.extend(['', 'This retrospective check uses the two latest UTC dates present for the selected areas. Forecast availability at issue is unverified.'])
    if source:
        out.extend(['', f'[Source observations]({source})'])
    return '\n'.join(out)+'\n'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', nargs='?', type=Path, default=SAMPLE)
    parser.add_argument('--source', help='Optional dated observation CSV link in this repository')
    args = parser.parse_args()
    try:
        with args.csv.open(encoding='utf-8-sig', newline='') as handle:
            print(report(handle, args.source), end='')
    except (OSError, ValueError, csv.Error):
        print('## Forecast peak window · UTC hour endings\n\nHold · check the source file, UTC fields and source link.')
        return 1
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
