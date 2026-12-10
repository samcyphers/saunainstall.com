#!/usr/bin/env python3
"""Verified credential badges (Licensed / Insured / Bonded) on proposals in the owner dashboard, and a link to
/credentials from the contractor dashboard. Badges come from public.contractor_badges() via js/si.js.
Run after wire-stripe.py and before recolor.py.

Usage: python3 tools/wire-badges.py homeowner|contractors <in.html> <out.html>
"""
import re, sys

kind, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
t = open(src, encoding="utf-8").read()
misses = []
SHIELD = ('<svg width="13" height="13" viewBox="0 0 24 24" aria-hidden="true" style="display: block; flex: none;"><path d="M12 2.2l8 3v6.3c0 5.2-3.4 9.1-8 10.3-4.6-1.2-8-5.1-8-10.3V5.2z" fill="#1D4F7C"></path>'
          '<path d="M8.2 12.2l2.6 2.6 5-5.2" fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"></path></svg>')
PILL = ('<span style="display: {{ p.%s }}; align-items: center; gap: 5px; font-size: 12px; font-weight: 800; color: #1D4F7C; background: #E6EDF5; '
        'border: 1px solid #C5D0DC; padding: 3px 9px 3px 6px; border-radius: 999px; white-space: nowrap;">' + SHIELD + '%s</span>')

if kind == "homeowner" and "p.licDisplay" not in t:
    row = ('<div style="display: {{ p.badgeRow }}; gap: 6px; flex-wrap: wrap; margin-top: 8px;" aria-label="Verified credentials">'
           + PILL % ("licDisplay", "Licensed") + PILL % ("insDisplay", "Insured") + PILL % ("bondDisplay", "Bonded") + '</div>')
    old = '<div style="font-size: 14px; color: #7B8595; margin-top: 5px;">{{ p.meta }}</div>'
    if t.count(old) != 1:
        misses.append("proposal meta line not found")
    else:
        t = t.replace(old, old + "\n                    " + row)
    old = 'amount: this.money(p.amount), start: p.start, rating: p.rating,'
    if t.count(old) != 1:
        misses.append("proposal mapping not found")
    else:
        t = t.replace(old, old + '\n        badgeRow: p.licensed || p.insured || p.bonded ? "flex" : "none",'
                              ' licDisplay: p.licensed ? "inline-flex" : "none", insDisplay: p.insured ? "inline-flex" : "none", bondDisplay: p.bonded ? "inline-flex" : "none",')
    # the old fixed "Verified contractor" label under the price is gone (si.js sends ""): hide the empty line
    t = t.replace('<div style="font-size: 13px; color: #7B8595; margin-top: 5px;">{{ p.rating }}</div>', '')

if kind == "contractors" and "/credentials" not in t:
    link = ('<a href="/credentials" style="display: flex; align-items: center; justify-content: center; gap: 8px; width: 100%; margin-top: 10px; '
            'min-height: 46px; font-size: 15px; font-weight: 700; border-radius: 11px; border: 1px solid #C5D0DC; color: #1D4F7C; text-decoration: none; background: #FFFFFF;">'
            + SHIELD.replace('width="13" height="13"', 'width="16" height="16"') + 'Get verified badges (license, insurance, bond)</a>')
    t, n = re.subn(r'(<button type="button" sc-camel-on-click="\{\{ goPayment \}\}" style="width: 100%;[^"]*"[^>]*>\{\{ memberBtnLabel \}\}</button>)',
                   lambda m: m.group(1) + "\n                " + link, t, count=1)
    if n != 1:
        misses.append("contractor dashboard membership button not found")

open(dst, "w", encoding="utf-8").write(t)
if misses:
    sys.exit("MISSES:\n  " + "\n  ".join(misses))
print(kind, "badges wired")
