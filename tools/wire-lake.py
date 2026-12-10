#!/usr/bin/env python3
"""Lake Night look for the contractor and owner flows (design-tool bundles): the navy header used on the homepage,
a navy title band behind the top of each step, and the orange primary action. CSS only, in <style id="si-lake">,
so the flows keep working. Run after wire-badges.py and before recolor.py (it leaves these colors alone).

Usage: python3 tools/wire-lake.py contractors|homeowner <in.html> <out.html>
"""
import re, sys

kind, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
t = open(src, encoding="utf-8").read()

HEADER = ('header{background:rgba(14,34,54,.96)!important;border-bottom-color:rgba(255,255,255,.08)!important}'
          'header a,header button,header summary,header b{color:#FFFFFF!important}'
          'header nav a{color:#C9D8E8!important}header nav a:hover{color:#FFFFFF!important}'
          'header details > div a{color:#121A26!important}'
          'header [data-m~="hide"] a,header [data-m~="hide"] button,header summary,header a[data-si-call][data-m~="mshow"]{border-color:rgba(255,255,255,.28)!important;background:transparent!important}'
          'header a[href="/"] > span{background:#F08A3C!important}header a[href="/"] > span i{border-color:#121A26!important}'
          'header a[href="/"] b span{color:#F2B07E!important}header [data-si-call] svg{stroke:#F08A3C!important}header summary svg{color:#F2B07E!important}')
# navy band: a full-width navy area behind the top of the page (title, step rail), cards float over it
BAND = ('body{background:#F5F7FA}'
        'header + section,header + main,header + div{position:relative;z-index:0}'
        'header + section::before,header + main::before,header + div::before{content:"";position:absolute;z-index:-1;left:0;right:0;top:0;height:330px;'
        'background:radial-gradient(700px 420px at 12% 0%,#1D4F7C 0%,rgba(29,79,124,0) 70%),radial-gradient(520px 320px at 88% 130%,rgba(240,138,60,.32) 0%,rgba(240,138,60,0) 70%),'
        'radial-gradient(rgba(255,255,255,.09) 1.2px,transparent 1.2px) 0 0/22px 22px,#0E2236}')
# (the runtime writes inline colors as rgb(), so attribute selectors match that form)
# orange = the primary action (text on orange is ink); the contractor page's "See open projects" becomes the outlined second choice
ACTIONS = ('button[style*="background: rgb(29, 79, 124)"],a[style*="background: rgb(29, 79, 124)"]{background:#F08A3C!important;color:#121A26!important;font-weight:800!important;border-color:#F08A3C!important}'
           'button[style*="background: rgb(29, 79, 124)"]:hover,a[style*="background: rgb(29, 79, 124)"]:hover{background:#F6A867!important}'
           'button[style*="background: rgb(29, 79, 124)"] svg,a[style*="background: rgb(29, 79, 124)"] svg{color:#121A26!important}'
           'a[href="/projects"][style*="background: rgb(240, 138, 60)"]{background:transparent!important;color:#FFFFFF!important;border:1px solid rgba(255,255,255,.4)!important}')
CARDS = '[data-m~="pad2"]{border-top:6px solid #F08A3C!important;box-shadow:0 20px 44px -26px rgba(18,26,38,.35)!important}'
# Phones: footer links wrap instead of running off the screen
FOOT = '@media (max-width:600px){footer div:has(> a){flex-wrap:wrap;row-gap:10px}}'
CSS = '<style id="si-lake">' + HEADER + ACTIONS + CARDS + FOOT + '</style>'

t = re.sub(r'<style id="si-lake">.*?</style>', "", t, flags=re.S)
if "</head>" not in t:
    sys.exit("MISS: no </head>")
t = t.replace("</head>", CSS + "\n</head>", 1)
open(dst, "w", encoding="utf-8").write(t)
print(kind, "Lake Night header")
