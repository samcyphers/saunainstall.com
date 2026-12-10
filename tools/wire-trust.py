#!/usr/bin/env python3
"""Trust and contact changes, run after wire-home.py and before recolor.py.

Usage: python3 tools/wire-trust.py index|contractors|homeowner <in.html> <out.html>

All three pages:
  - tap-to-call phone number in the header (number + icon on desktop, icon button on phones)
  - no italic serif accents in headings (plain text instead)
Homepage:
  - hero photo: the sample "Northwood Sauna Co." and "4 quotes" cards are replaced by the
    100% Satisfaction Guarantee card (shield icon)
  - trust row under the form: guarantee, payment held until the job is done, licensed/insured/bonded
Colors are written in the design tool's original palette; recolor.py maps them to Lake.
"""
import re, sys

PHONE_DISPLAY = "(360) 797-9041"
PHONE_TEL = "+13607979041"

kind, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
t = open(src, encoding="utf-8").read()
misses = []

PHONE_SVG = ('<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" '
             'stroke-linejoin="round" aria-hidden="true" style="display: block; flex: none;"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 '
             '19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 '
             '2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"></path></svg>')
SHIELD_SVG = ('<svg width="{s}" height="{s}" viewBox="0 0 24 24" aria-hidden="true" style="display: block; flex: none;">'
              '<path d="M12 2.2l8 3v6.3c0 5.2-3.4 9.1-8 10.3-4.6-1.2-8-5.1-8-10.3V5.2z" fill="{c}"></path>'
              '<path d="M8.2 12.2l2.6 2.6 5-5.2" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"></path></svg>')
LOCK_SVG = ('<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
            'aria-hidden="true" style="display: block; flex: none;"><rect x="4" y="11" width="16" height="10" rx="2"></rect><path d="M8 11V7.5a4 4 0 0 1 8 0V11"></path></svg>')
CHECK_SVG = ('<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
             'aria-hidden="true" style="display: block; flex: none;"><circle cx="12" cy="12" r="9.2"></circle><path d="M8 12.3l2.7 2.7L16 9.6"></path></svg>')

# ---------- header phone ----------
h0, h1 = t.find("<header"), t.find("</header>")
head = t[h0:h1]
if "data-si-call" not in head:
    desk = ('<a href="tel:%s" data-si-call="" style="display: inline-flex; align-items: center; gap: 8px; font-size: 15.5px; font-weight: 700; '
            'color: #272019; white-space: nowrap; padding: 9px 6px;" style-hover="color: #8A5424;">%s%s</a>' % (PHONE_TEL, PHONE_SVG.format(s=17, c="#8A5424"), PHONE_DISPLAY))
    mob = ('<a href="tel:%s" data-m="mshow" data-si-call="" aria-label="Call %s" style="display: none; margin-left: auto; width: 44px; height: 44px; '
           'border-radius: 11px; border: 1px solid #D8C8AF; padding: 12px; box-sizing: border-box;">%s</a>' % (PHONE_TEL, PHONE_DISPLAY, PHONE_SVG.format(s=18, c="#8A5424")))
    n1 = n2 = 0
    head, n1 = re.subn(r'(<div data-m="hide" style="display: flex; align-items: center; gap: 10px;[^"]*">)', lambda m: m.group(1) + "\n        " + desk, head, count=1)
    # phones: the call button takes the auto margin, Resources sits beside it
    head, n2 = re.subn(r'(<a href="/resources" data-m="mshow" data-si-res="" style="display: none; )margin-left: auto; ',
                       lambda m: mob + "\n      " + m.group(1) + "margin-left: 6px; ", head, count=1)
    if not (n1 and n2):
        misses.append("header: phone anchors not found (desktop %d, phone %d)" % (n1, n2))
    t = t[:h0] + head + t[h1:]

# room for the phone number: drop "List your sauna project" from the desktop nav (the hero form and the
# phone bar cover it), let the header run a little wider, and on phones under 430px keep Resources in the footer only
h0, h1 = t.find("<header"), t.find("</header>")
head = t[h0:h1]
head = re.sub(r'\s*<a href="/list-project" style="font-size: 15\.5px;[^"]*"[^>]*>List your sauna project</a>', "", head, count=1)
head = head.replace('<div data-m="wrap" style="max-width: 1180px;', '<div data-m="wrap" style="max-width: 1320px;', 1)
t = t[:h0] + head + t[h1:]
t = t.replace('@media (max-width:359px){header a[data-si-res]{display:none!important}}', '@media (max-width:430px){header a[data-si-res]{display:none!important}}', 1)

# ---------- no italic accents ----------
t = re.sub(r"<em style=\"font-family: 'Newsreader', serif;[^\"]*\">(.*?)</em>", r"\1", t, flags=re.S)
t = re.sub(r"<span style=\"font-family: 'Newsreader', serif;[^\"]*font-style: italic;[^\"]*\">(.*?)</span>", r"\1", t, flags=re.S)
if re.search(r"<em style=\"font-family: 'Newsreader'", t):
    misses.append("italic accents remain")

# ---------- homepage hero ----------
if kind == "index":
    card = ('<div data-m="fl" data-si-guarantee="" style="position: absolute; left: -26px; bottom: 56px; max-width: 340px; background: #FFFDF9; '
            'border: 1px solid #E4D8C5; border-radius: 16px; box-shadow: 0 30px 60px -20px rgba(42,34,25,.30), 0 4px 12px rgba(42,34,25,.08); '
            'padding: 16px 18px; display: flex; align-items: flex-start; gap: 13px;">'
            + SHIELD_SVG.format(s=40, c="#8A5424") +
            '<div><div style="font-size: 16px; font-weight: 800; letter-spacing: -.01em;">100% Satisfaction Guarantee</div>'
            '<div style="font-size: 13.5px; line-height: 1.45; color: #6B6253; margin-top: 3px;">Your payment stays with saunainstall until you\'re happy with the install. <a href="/terms#guarantee" style="color: #8A5424; font-weight: 700; text-decoration: underline; text-underline-offset: 3px;">How it works</a></div></div></div>')
    if "data-si-guarantee" not in t:
        t, n = re.subn(r'<div data-m="fl" style="position: absolute; left: -26px;.*?Northwood Sauna Co\..*?</div>\s*</div>\s*</div>', card, t, count=1, flags=re.S)
        if n != 1:
            misses.append("hero: Northwood card not found")
        t, n = re.subn(r'\s*<div data-m="fr" style="position: absolute; right: -22px;.*?quotes</div>\s*</div>', "", t, count=1, flags=re.S)
        if n != 1:
            misses.append("hero: quotes card not found")
    item = '<span style="display: inline-flex; align-items: center; gap: 8px; font-size: 14.5px; font-weight: 700; color: #3B3228;">%s%s</span>'
    row = ('<div data-si-trust="" style="display: flex; flex-wrap: wrap; gap: 10px 24px; margin-top: 24px; align-items: center;">'
           + item % (SHIELD_SVG.format(s=20, c="#8A5424"), "100% Satisfaction Guarantee")
           + item % (LOCK_SVG.format(s=20, c="#8A5424"), "Payment held until the job is done")
           + item % (CHECK_SVG.format(s=20, c="#8A5424"), "Licensed, Insured &amp; Bonded Professionals") + '</div>')
    t, n = re.subn(r'<div data-si-trust="".*?</div>|<div style="display: flex; flex-wrap: wrap; gap: 8px 22px; margin-top: 26px; align-items: center;">\s*'
                   r'<span[^>]*>Licensed, Insured &amp; Bonded Professionals</span>\s*</div>', row, t, count=1, flags=re.S)
    if n != 1:
        misses.append("hero: trust row not found")

open(dst, "w", encoding="utf-8").write(t)
if misses:
    sys.exit("MISSES:\n  " + "\n  ".join(misses))
print(kind, "trust and contact changes applied")
