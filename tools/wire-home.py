#!/usr/bin/env python3
"""Homepage content fixes, run after wire-site.py (and before recolor.py, which sets the final colors):
  - removes the "4.9 avg rating" and "2,400+ saunas installed" hero stats (not real figures)
  - hero headline: "Professional Nationwide Sauna Installation & Assembly"
  - trust line under the hero form: "Licensed, Insured & Bonded Professionals"
  - brand row: "Our installers assemble" + the brands, scrolling one after another (a ticker);
    names as each brand spells them. Swap in logo images once the logo files are on hand.

Usage: python3 tools/wire-home.py <in.html> <out.html>
"""
import re, sys
from html import escape

BRANDS = ["Golden Designs", "Dynamic Saunas", "SaunaLife", "Maxxus Saunas", "SunRay Saunas", "Auroom",
          "Dundalk LeisureCraft", "Finnmark Designs", "Leil Saunas", "Redwood Outdoors", "SISU Saunas",
          "Nootka Saunas", "SaunaBox", "Sun Home Saunas", "Almost Heaven Saunas", "TylöHelo", "Sunlighten", "Clearlight"]
LABEL = "Our installers assemble"
TRUST = "Licensed, Insured &amp; Bonded Professionals"

CSS = ('<style id="si-marquee">'
       '.si-mq{overflow:hidden;flex:1 1 100%;-webkit-mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent);'
       'mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent)}'
       '.si-mq-track{display:flex;width:max-content;animation:si-mq 60s linear infinite}'
       '.si-mq:hover .si-mq-track{animation-play-state:paused}'
       '.si-mq-set{display:flex;align-items:center;gap:40px;padding-right:40px}'
       '@keyframes si-mq{from{transform:translateX(0)}to{transform:translateX(-50%)}}'
       '@media (max-width:760px){.si-mq-track{animation-duration:45s}.si-mq-set{gap:28px;padding-right:28px}}'
       '@media (prefers-reduced-motion:reduce){.si-mq{-webkit-mask-image:none;mask-image:none}.si-mq-track{animation:none;width:auto}'
       '.si-mq-set{flex-wrap:wrap;gap:6px 22px}.si-mq-set[aria-hidden]{display:none}}'
       '</style>')

src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
misses = []

# styles for the ticker, in the page head
t = re.sub(r'<style id="si-marquee">.*?</style>', "", t, flags=re.S)
anchor = '<style id="si-phone-header">'
if anchor in t:
    t = t.replace(anchor, CSS + anchor, 1)
else:
    misses.append("head: no si-phone-header style to anchor the ticker CSS")

# hero stats: drop the rating and install count (and the dot after each)
dot = r'\s*<span style="width: 4px; height: 4px; border-radius: 50%; background: #[0-9A-Fa-f]{6};"></span>'
for pat in [r'\s*<span[^>]*><span[^>]*>★★★★★</span> 4\.9 avg rating</span>' + dot,
            r'\s*<span[^>]*>2,400\+ saunas installed</span>' + dot]:
    t = re.sub(pat, "", t)
if "4.9 avg" in t or "2,400+" in t:
    misses.append("hero stats still present")

# hero headline
EM = "<em style=\"font-family: 'Newsreader', serif; font-style: italic; font-weight: 400; letter-spacing: -.01em; color: #8A5424;\">%s</em>"
HEADLINE = "Professional Nationwide Sauna Installation &amp; Assembly"
t, n = re.subn(r'(<h1 style="margin: 20px 0 0; font-size: clamp\(40px, 5\.4vw, 67px\);[^"]*">).*?(</h1>)',
               lambda m: m.group(1) + HEADLINE + m.group(2), t, count=1, flags=re.S)
if n != 1:
    misses.append("hero headline not found")

t, n = re.subn(r'>Licensed &amp; insured pros<|>Licensed, Insured &amp; Bonded Professionals<', ">" + TRUST + "<", t)
if n != 1:
    misses.append("trust line found %dx" % n)

# brand row: replace whatever sits after the label (placeholders, a names row or an older ticker)
item = '<span style="font-size: 15px; font-weight: 700; letter-spacing: -.01em; color: #6B6253; white-space: nowrap;">%s</span>'
names = "".join(item % escape(b) for b in BRANDS)
ticker = ('<div class="si-mq" role="region" aria-label="Sauna brands our installers assemble"><div class="si-mq-track">'
          '<div class="si-mq-set">' + names + '</div><div class="si-mq-set" aria-hidden="true">' + names + '</div></div></div>')
row = re.compile(r'(<span[^>]*>(?:Trained on the brands you buy|' + re.escape(LABEL) + r')</span>\s*)'
                 r'(<div class="si-mq".*?</div></div></div>|<div style="display: flex; gap:[^"]*">.*?</div>)', re.S)
m = row.search(t)
if not m:
    misses.append("brand row not found")
else:
    label = re.sub(r'>[^<]*</span>', '>' + LABEL + '</span>', m.group(1), count=1)
    t = t[:m.start()] + label + ticker + t[m.end():]
t = t.replace('padding: 22px 28px; display: flex; align-items: center; gap: 30px; flex-wrap: wrap;',
              'padding: 22px 28px; display: flex; align-items: center; gap: 10px 30px; flex-wrap: wrap;', 1)

open(dst, "w", encoding="utf-8").write(t)
if misses:
    sys.exit("MISSES:\n  " + "\n  ".join(misses))
print("homepage content fixed")
