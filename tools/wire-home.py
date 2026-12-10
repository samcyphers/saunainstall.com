#!/usr/bin/env python3
"""Homepage content fixes, run after wire-site.py:
  - removes the "4.9 avg rating" and "2,400+ saunas installed" hero stats (not real figures yet)
  - fills the brand row with the sauna brands our installers assemble (names as text; swap in
    logo images once the brands' logo files are on hand)

Usage: python3 tools/wire-home.py <in.html> <out.html>
"""
import re, sys

BRANDS = ["Golden Designs", "Dynamic Saunas", "SaunaLife", "Maxxus", "SunRay Saunas", "Auroom", "Dundalk LeisureCraft", "Finnmark Designs",
          "Leil", "Redwood Outdoors", "Sisu Saunas", "Nootka Saunas", "Saunabox", "SunHome Saunas", "Almost Heaven", "Tylo Helo", "Sunlighten", "Clearlight"]
TRUST = "Licensed, Insured &amp; Bonded Professionals"
LABEL = "Our installers assemble"

src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
misses = []

# hero stats: drop the rating and install count (and the dot after each), keep "Licensed & insured pros"
dot = r'\s*<span style="width: 4px; height: 4px; border-radius: 50%; background: #[0-9A-Fa-f]{6};"></span>'
for pat in [r'\s*<span[^>]*><span[^>]*>★★★★★</span> 4\.9 avg rating</span>' + dot,
            r'\s*<span[^>]*>2,400\+ saunas installed</span>' + dot]:
    t, n = re.subn(pat, "", t)
    if n != 1 and ("4.9 avg" in t or "2,400+" in t):
        misses.append("stat: " + pat[:40])

# brand row
pill = r'<span style="font-family: ui-monospace, monospace;[^"]*">BRAND LOGO</span>'
found = len(re.findall(pill, t))
if found:
    names = "\n          ".join(
        '<span style="font-size: 15px; font-weight: 700; letter-spacing: -.01em; color: #6B6253; white-space: nowrap; padding: 6px 0;">%s</span>' % b
        for b in BRANDS)
    t = re.sub(r'(?:' + pill + r'\s*)+', names + "\n        ", t, count=1)
    t = t.replace(">Trained on the brands you buy<", ">" + LABEL + "<")
    t = t.replace('<div style="display: flex; gap: 14px; flex-wrap: wrap; flex: 1;">',
                  '<div style="display: flex; gap: 6px 22px; flex-wrap: wrap; flex: 1 1 100%; align-items: center;">', 1)
else:
    row = re.search(r'(<div style="display: flex; gap: 6px 22px; flex-wrap: wrap; flex: 1 1 100%; align-items: center;">)(.*?)(</div>)', t, re.S)
    if not row:
        misses.append("brand row: no BRAND LOGO placeholders and no brand-name row")
    else:
        names = "\n          ".join(
            '<span style="font-size: 15px; font-weight: 700; letter-spacing: -.01em; color: #6B6253; white-space: nowrap; padding: 6px 0;">%s</span>' % b
            for b in BRANDS)
        t = t[:row.start(2)] + "\n          " + names + "\n        " + t[row.end(2):]

# trust line under the hero form
t, n = re.subn(r'>Licensed &amp; insured pros<|>Licensed, Insured &amp; Bonded Professionals<', ">" + TRUST + "<", t)
if n != 1:
    misses.append("trust line found %dx" % n)

t = t.replace('padding: 22px 28px; display: flex; align-items: center; gap: 30px; flex-wrap: wrap;',
              'padding: 22px 28px; display: flex; align-items: center; gap: 10px 30px; flex-wrap: wrap;', 1)
open(dst, "w", encoding="utf-8").write(t)
if misses:
    sys.exit("MISSES:\n  " + "\n  ".join(misses))
print("homepage content fixed")
