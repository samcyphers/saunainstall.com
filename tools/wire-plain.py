#!/usr/bin/env python3
"""Lake Night look for the plain pages (support, privacy, terms, projects, resources, reset-password, team):
navy header with the orange logo tile, a full-width navy title band with the hero's glows and dot texture,
white cards on the light ground, navy footer. Adds <style id="si-lake"> before </head> (replaced on re-run).

Usage: python3 tools/wire-plain.py <page.html> [...]
"""
import re, sys

BAND = ("radial-gradient(700px 420px at 12% 0%,#1D4F7C 0%,rgba(29,79,124,0) 70%),"
        "radial-gradient(520px 320px at 88% 130%,rgba(240,138,60,.32) 0%,rgba(240,138,60,0) 70%),"
        "radial-gradient(rgba(255,255,255,.09) 1.2px,transparent 1.2px) 0 0/22px 22px,#0E2236")
CSS = ('<style id="si-lake">'
       'body{overflow-x:hidden;font-family:"Hanken Grotesk",system-ui,sans-serif}'
       # header
       '.nav{background:#0E2236!important;border-bottom:1px solid rgba(255,255,255,.08)!important}'
       '.logo{color:#FFFFFF!important}.logo i{background:#F08A3C!important}.logo i svg path{stroke:#121A26!important}.logo b{color:#F2B07E!important}'
       '.navlinks a{color:#C9D8E8!important}.navlinks a:hover{color:#FFFFFF!important}'
       '.call{color:#FFFFFF!important}.call svg{stroke:#F08A3C!important}'
       '@media (max-width:760px){.call{border-color:rgba(255,255,255,.28)!important}}'
       # title band (full width behind .hero, which sits inside the centered main)
       '.hero{position:relative;z-index:0;color:#FFFFFF;padding:48px 0 44px!important;margin-bottom:28px}'
       '.hero::before{content:"";position:absolute;z-index:-1;top:0;bottom:0;left:50%;width:100vw;transform:translateX(-50%);background:' + BAND + '}'
       '.hero h1{color:#FFFFFF;font-weight:800;letter-spacing:-.035em}'
       '.hero .btn{background:#F08A3C!important;border-color:#F08A3C!important;color:#121A26!important;font-weight:800}.hero .btn:hover{background:#F6A867!important}'
       '.hero .btn.ghost{background:transparent!important;border-color:rgba(255,255,255,.4)!important;color:#FFFFFF!important}.hero .btn.ghost:hover{background:rgba(255,255,255,.08)!important}'
       '.hero .meta,.hero .intro,.hero p{color:#C9D8E8!important}.hero a{color:#F2B07E}'
       '.card,.sup-card,.toc,.faq details{box-shadow:0 20px 44px -26px rgba(18,26,38,.35)}'
       '.card:first-child,.contact{border-top:6px solid #F08A3C}'
       # buttons: one orange action; text on orange is ink
       '.help a,.mail a.btn,a.btn,.btn{background:#F08A3C;color:#121A26}'
       '.foot{background:#0E2236!important;color:#C9D8E8!important}.foot a{color:#C9D8E8!important}'
       '@media (max-width:760px){.hero{padding:30px 0 30px!important}}'
       '</style>')
# reset-password has no .hero: its first heading and line sit on a navy band at the top of the page
CSS_RESET = ('<style id="si-lake-reset">'
             'body{background:linear-gradient(180deg,transparent 0,transparent 0) , #F5F7FA}'
             'main{position:relative;z-index:0}'
             'main::before{content:"";position:absolute;z-index:-1;left:50%;width:100vw;transform:translateX(-50%);top:0;height:230px;background:' + BAND + '}'
             'main section > h1{color:#FFFFFF}main section > .sub{color:#C9D8E8}'
             'main .card{border-top:6px solid #F08A3C;box-shadow:0 20px 44px -26px rgba(18,26,38,.35)}'
             '.btn{background:#F08A3C!important;color:#121A26!important;font-weight:800}.btn:hover{background:#F6A867!important}'
             '@media (max-width:760px){main::before{height:210px}}'
             '</style>')
# team (staff page): navy header only
CSS_TEAM = ('<style id="si-lake">header{background:#0E2236!important;border-bottom-color:rgba(255,255,255,.08)!important}'
            'header .logo{color:#FFFFFF!important}header .logo span{color:#F2B07E!important}header .muted{color:#C9D8E8!important}</style>')

for path in sys.argv[1:]:
    t = open(path, encoding="utf-8").read()
    t = re.sub(r'<style id="si-lake(?:-reset)?">.*?</style>', "", t, flags=re.S)
    css = CSS_TEAM if path.endswith("team.html") else CSS + (CSS_RESET if path.endswith("reset-password.html") else "")
    if "</head>" not in t:
        sys.exit("MISS: no </head> in " + path)
    t = t.replace("</head>", css + "</head>", 1)
    open(path, "w", encoding="utf-8").write(t)
    print(path, "Lake Night")
