#!/usr/bin/env python3
"""Homepage hero, design A "Lake Night" (chosen Dec 2026): navy hero with dotted texture and orange glow, the install
photo on a slanted edge at the right, extra-bold headline with "Nationwide" on an orange highlight, the
"Have you purchased a sauna?" card with big icon answers, guarantee card on the photo, navy header on this page.
Run after wire-purchase.py and wire-trust.py (keeps their bindings), then recolor.py (it leaves these Lake colors alone).

Usage: python3 tools/wire-hero.py <in.html> <out.html>      (homepage only)
"""
import re, sys
from urllib.parse import quote

src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
misses = []

PHOTO = re.search(r'<img src="([0-9a-f-]{36})" alt="Finished arch sauna install"', t)
SHIELD = ('<svg width="{s}" height="{s}" viewBox="0 0 24 24" aria-hidden="true" style="display: block; flex: none;">'
          '<path d="M12 2.2l8 3v6.3c0 5.2-3.4 9.1-8 10.3-4.6-1.2-8-5.1-8-10.3V5.2z" fill="{c}"></path>'
          '<path d="M8.2 12.2l2.6 2.6 5-5.2" fill="none" stroke="{k}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"></path></svg>')
LOCK = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#F2B07E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
        'aria-hidden="true" style="display: block; flex: none;"><rect x="4" y="11" width="16" height="10" rx="2"></rect><path d="M8 11V7.5a4 4 0 0 1 8 0V11"></path></svg>')
CHECK = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#F2B07E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
         'aria-hidden="true" style="display: block; flex: none;"><circle cx="12" cy="12" r="9.2"></circle><path d="M8 12.3l2.7 2.7L16 9.6"></path></svg>')


def icon(paths, color):
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="%s" stroke-width="2" '
           'stroke-linecap="round" stroke-linejoin="round">%s</svg>' % (color, paths))
    return 'url("data:image/svg+xml,%s")' % quote(svg)


ICONS = [
    '<path d="M3 10.5L12 4l9 6.5V20a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/><path d="M9 14l2 2 4-4"/>',      # here
    '<path d="M2 6h11v10H2z"/><path d="M13 9h4.5l3.5 3.6V16h-8"/><circle cx="6.5" cy="17.5" r="1.8"/><circle cx="16.5" cy="17.5" r="1.8"/>',  # on the way
    '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',                                     # not yet
]
icon_css = "".join(
    '.si-tiles button:nth-child(%d)::before{background-image:%s}.si-tiles button:nth-child(%d)[aria-pressed="true"]::before{background-image:%s}'
    % (i + 1, icon(p, "#1D4F7C"), i + 1, icon(p, "#E07020")) for i, p in enumerate(ICONS))

CSS = ('<style id="si-hero-a">'
       # navy header on the homepage
       'header{background:rgba(14,34,54,.94)!important;border-bottom-color:rgba(255,255,255,.08)!important}'
       'header a,header button,header summary,header b{color:#FFFFFF!important}'
       'header nav a{color:#C9D8E8!important}header nav a:hover{color:#FFFFFF!important}'
       'header details > div a{color:#121A26!important}'
       'header [data-m~="hide"] a,header [data-m~="hide"] button,header summary,header a[data-si-call][data-m~="mshow"]{border-color:rgba(255,255,255,.28)!important;background:transparent!important}'
       'header a[href="/"] > span{background:#F08A3C!important}header a[href="/"] > span i{border-color:#121A26!important}'
       'header a[href="/"] b span{color:#F2B07E!important}header [data-si-call] svg{stroke:#F08A3C!important}header summary svg{color:#F2B07E!important}'
       # hero
       '.si-hero{position:relative;overflow:hidden;background:#0E2236;color:#FFFFFF;min-height:780px}'
       '.si-hero-bg{position:absolute;inset:0;background:radial-gradient(900px 600px at 18% 30%,#1D4F7C 0%,rgba(29,79,124,0) 70%),radial-gradient(700px 500px at 55% 115%,rgba(240,138,60,.35) 0%,rgba(240,138,60,0) 70%)}'
       '.si-hero-dots{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.09) 1.2px,transparent 1.2px);background-size:22px 22px}'
       '.si-hero-photo{position:absolute;right:0;top:0;bottom:0;width:42%;clip-path:polygon(14% 0,100% 0,100% 100%,0 100%)}'
       '.si-hero-photo img{width:100%;height:100%;object-fit:cover;display:block}'
       '.si-hero-photo::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(14,34,54,.55) 0%,rgba(14,34,54,0) 40%)}'
       '.si-hero-in{position:relative;max-width:1320px;margin:0 auto;padding:56px 28px 64px;box-sizing:border-box}'
       '.si-hero-copy{width:58%;max-width:760px;display:flex;flex-direction:column;gap:22px}'
       '.si-hero h1{margin:0;font-size:clamp(40px,4.6vw,66px);line-height:1.0;letter-spacing:-.04em;font-weight:800;color:#FFFFFF}'
       '.si-hl{background:linear-gradient(180deg,transparent 70%,#F08A3C 70%,#F08A3C 94%,transparent 94%);padding:0 .04em}'
       '.si-hero-sub{margin:0;font-size:19px;line-height:1.5;color:#C9D8E8;max-width:31em}'
       '.si-card{background:#FFFFFF;color:#121A26;border-radius:22px;padding:22px 22px 18px;box-shadow:0 30px 70px -24px rgba(0,0,0,.6);border-top:6px solid #F08A3C;max-width:640px;box-sizing:border-box}'
       '.si-card legend{font-size:24px;font-weight:900;letter-spacing:-.02em;padding:0;margin:0 0 14px;color:#121A26}'
       '.si-tiles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}'
       '.si-tiles button{min-height:88px!important;display:flex!important;flex-direction:column;align-items:center;justify-content:center;gap:8px;font-size:16px!important;font-weight:800!important;border-radius:14px!important}'
       '.si-tiles button::before{content:"";width:26px;height:26px;background:center/contain no-repeat}'
       + icon_css +
       '.si-row{display:grid;grid-template-columns:190px minmax(0,1fr);gap:10px;align-items:end;margin-top:14px}'
       '.si-zip{display:flex;flex-direction:column;gap:5px;font-size:12.5px;font-weight:800;letter-spacing:.04em;color:#576273}'
       '.si-zip input{font-family:inherit;font-size:17px;font-weight:600;height:56px;border-radius:12px;padding:0 16px;background:#F5F7FA;color:#121A26;box-sizing:border-box;width:100%}'
       '.si-go{height:56px;border:0;border-radius:12px;background:#F08A3C;color:#121A26;font-family:inherit;font-size:19px;font-weight:900;cursor:pointer;box-shadow:0 10px 24px -10px rgba(240,138,60,.9)}'
       '.si-go:hover{background:#F6A867}'
       '.si-fine{margin:12px 0 0;font-size:13px;color:#576273;text-align:center}'
       '.si-trust{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:10px 26px;font-size:15px;font-weight:800;color:#FFFFFF}'
       '.si-trust li{display:flex;align-items:center;gap:8px}'
       '.si-gcard{position:absolute;right:40px;bottom:40px;z-index:2;background:#FFFFFF;color:#121A26;border-radius:18px;padding:16px 18px;width:310px;display:flex;gap:12px;align-items:flex-start;box-shadow:0 24px 50px -18px rgba(0,0,0,.55)}'
       '.si-gcard strong{display:block;font-size:16px;font-weight:900}.si-gcard span{display:block;margin-top:3px;font-size:13.5px;line-height:1.45;color:#576273}'
       '.si-gcard a{color:#1D4F7C;font-weight:800}'
       '@media (max-width:1100px){.si-hero-copy{width:62%}.si-hero-photo{width:38%}.si-gcard{display:none}}'
       '@media (max-width:860px){.si-hero{min-height:0}.si-hero-photo{position:absolute;left:0;right:0;top:0;bottom:auto;width:auto;height:460px;clip-path:none}.si-hero-photo img{object-position:center 35%}.si-hero-photo::after{background:linear-gradient(180deg,rgba(14,34,54,.30) 0%,rgba(14,34,54,.55) 45%,#0E2236 100%)}.si-hero-in{padding:130px 16px 20px}.si-hero-copy{width:auto}.si-hero h1{font-size:34px;line-height:1.03;text-shadow:0 2px 18px rgba(0,0,0,.45)}.si-hero-sub{font-size:15.5px;color:#E3ECF5;text-shadow:0 1px 10px rgba(0,0,0,.5)}.si-card{padding:16px;border-radius:18px}.si-card legend{font-size:20px;margin-bottom:10px}'
       '.si-tiles{gap:7px}.si-tiles button{min-height:74px!important;font-size:14px!important;padding:8px 4px!important}'
       '.si-row{grid-template-columns:1fr;gap:12px}.si-go{height:54px;font-size:18px}.si-trust{font-size:14.5px;flex-direction:column;gap:8px}}'
       '</style>')

if "si-hero-a" in t:
    t = re.sub(r'<style id="si-hero-a">.*?</style>', lambda m: CSS, t, count=1, flags=re.S)
if "class=\"si-hero\"" not in t:
    t = t.replace("</head>", CSS + "\n</head>", 1) if "</head>" in t else t
    if 'id="si-hero-a"' not in t:
        misses.append("head: </head> not found")

    photo_id = PHOTO.group(1) if PHOTO else None
    if not photo_id:
        misses.append("hero photo not found")
    hero = (
        '<section class="si-hero" aria-label="Get free installation quotes">\n'
        '    <div class="si-hero-bg" aria-hidden="true"></div><div class="si-hero-dots" aria-hidden="true"></div>\n'
        '    <div class="si-hero-photo"><img src="%s" alt="Finished arch sauna install"></div>\n'
        '    <div class="si-hero-in">\n'
        '      <div class="si-hero-copy">\n'
        '        <h1>Professional <span class="si-hl">Nationwide</span> Sauna Installation &amp; Assembly</h1>\n'
        '        <p class="si-hero-sub">Installers for barrel, cube, indoor and infrared saunas in all 50 states. Free quotes, and your payment is held until the job is done.</p>\n'
        '        <div class="si-card">\n'
        '          <fieldset style="border: 0; margin: 0; padding: 0; min-width: 0;">\n'
        '            <legend>Have you purchased a sauna?</legend>\n'
        '            <div class="si-tiles"><sc-for list="{{ heroBuyOpts }}" as="o" hint-placeholder-count="3"><button type="button" aria-pressed="{{ o.pressed }}" sc-camel-on-click="{{ o.pick }}" style="font-family: inherit; line-height: 1.2; border: {{ o.bd }}; background: {{ o.bg }}; color: {{ o.fg }}; cursor: pointer; padding: 10px 6px;">{{ o.label }}</button></sc-for></div>\n'
        '            <span style="display: {{ heroBuyErr }}; color: #C0492F; font-size: 13px; margin-top: 8px; font-weight: 700;">Choose one to continue.</span>\n'
        '          </fieldset>\n'
        '          <div class="si-row">\n'
        '            <label class="si-zip" for="si-hero-zip">ZIP code<input id="si-hero-zip" inputmode="numeric" autocomplete="postal-code" maxlength="5" value="{{ heroZip }}" sc-camel-on-change="{{ onHeroZip }}" style="border: 1px solid {{ heroZipBd }};"></label>\n'
        '            <button type="button" class="si-go" sc-camel-on-click="{{ openModal }}">Get free quotes</button>\n'
        '          </div>\n'
        '          <span style="display: {{ heroZipErr }}; color: #C0492F; font-size: 13px; margin-top: 8px; font-weight: 700;">Enter a 5-digit ZIP code.</span>\n'
        '          <p class="si-fine">Free for homeowners · No obligation · No spam</p>\n'
        '        </div>\n'
        '        <ul class="si-trust">\n'
        '          <li>%s100%% Satisfaction Guarantee</li>\n'
        '          <li>%sPayment held until the job is done</li>\n'
        '          <li>%sLicensed, insured &amp; bonded pros get verified badges</li>\n'
        '        </ul>\n'
        '      </div>\n'
        '    </div>\n'
        '    <div class="si-gcard" data-si-guarantee="">%s<div><strong>100%% Satisfaction Guarantee</strong><span>Your payment stays with saunainstall until you\'re happy with the install. <a href="/terms#guarantee">How it works</a></span></div></div>\n'
        '  </section>'
    ) % (photo_id, SHIELD.format(s=22, c="#F08A3C", k="#0E2236"), LOCK, CHECK, SHIELD.format(s=40, c="#1D4F7C", k="#FFFFFF"))
    h = t.find("</header>")
    s = t.find('<section data-m="hero"', h)
    e = t.find("</section>", s)
    if h < 0 or s < 0 or e < 0:
        misses.append("hero section not found")
    else:
        t = t[:s] + hero + t[e + len("</section>"):]

    # answer cards: Lake Night colors (selected = orange edge on a warm tint)
    t, n = re.subn(r'pressed: on \? "true" : "false", bd: on \? "2px solid #[0-9A-Fa-f]{6}" : "1px solid #[0-9A-Fa-f]{6}", bg: on \? "#[0-9A-Fa-f]{6}" : "#[0-9A-Fa-f]{6}", fg: on \? "#[0-9A-Fa-f]{6}" : "#[0-9A-Fa-f]{6}"(, pick: \(\) => this\.setState\(\{ heroBuy)',
                   r'pressed: on ? "true" : "false", bd: on ? "2px solid #F08A3C" : "1px solid #DBE2EA", bg: on ? "#FFF1E6" : "#F5F7FA", fg: "#121A26"\1', t, count=1)
    if n != 1:
        misses.append("hero answer colors not found")

open(dst, "w", encoding="utf-8").write(t)
if misses:
    sys.exit("MISSES:\n  " + "\n  ".join(misses))
print("homepage hero: design A")
