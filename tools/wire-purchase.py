#!/usr/bin/env python3
""""Have you purchased a sauna?" as the first question, and a real hand-off from the homepage form.
Run after wire-trust.py and before recolor.py (colors are written in the original palette).

Usage: python3 tools/wire-purchase.py index|homeowner <in.html> <out.html>

index:     the hero form asks "Have you purchased a sauna?" (Yes, it's here / Yes, on the way / Not yet) and a ZIP,
           then opens /list-project?zip=&purchased= (the old demo pop-up, which saved nothing, is no longer opened).
homeowner: reads ?zip= and ?purchased= on arrival, asks the same question at the top of the project step
           (stored in projects.sauna_purchased), and lets "Not yet" owners skip brand and model.
"""
import re, sys

kind, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
t = open(src, encoding="utf-8").read()
misses = []

OPTS_JS = '[["here", "Yes, it\'s here"], ["on_the_way", "Yes, on the way"], ["not_yet", "Not yet"]]'
TILE = ('<button type="button" aria-pressed="{{ o.pressed }}" sc-camel-on-click="{{ o.pick }}" style="min-height: 50px; font-family: inherit; '
        'font-size: 15px; font-weight: 700; line-height: 1.2; border-radius: 11px; border: {{ o.bd }}; background: {{ o.bg }}; color: {{ o.fg }}; '
        'cursor: pointer; padding: 8px 6px;">{{ o.label }}</button>')
TILE_STYLE_JS = ('pressed: on ? "true" : "false", bd: on ? "2px solid #8A5424" : "1px solid #D8C8AF", '
                 'bg: on ? "#F4ECE0" : "#FCF8F1", fg: on ? "#8A5424" : "#272019"')


def rep(old, new, count=1):
    global t
    n = t.count(old)
    if n != count:
        misses.append("expected %dx, found %dx: %r" % (count, n, old[:80]))
        return
    t = t.replace(old, new)


def rep_re(pattern, new, flags=re.S):
    global t
    t2, n = re.subn(pattern, new, t, count=1, flags=flags)
    if n != 1:
        misses.append("regex not found: %r" % pattern[:80])
        return
    t = t2


if kind == "index" and "heroBuyOpts" not in t:
    fields = (
        '\n          <fieldset style="border: 0; margin: 0; padding: 0; min-width: 0;">'
        '\n            <legend style="font-size: 15.5px; font-weight: 700; color: #272019; padding: 0; margin: 2px 0 10px;">Have you purchased a sauna?</legend>'
        '\n            <div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px;">'
        '\n              <sc-for list="{{ heroBuyOpts }}" as="o" hint-placeholder-count="3">' + TILE + '</sc-for>'
        '\n            </div>'
        '\n            <span style="display: {{ heroBuyErr }}; color: #C0492F; font-size: 12.5px; margin-top: 6px; font-weight: 600;">Choose one to continue.</span>'
        '\n          </fieldset>'
        '\n          <div style="position: relative; margin-top: 10px;">'
        '\n            <label for="si-hero-zip" style="position: absolute; top: 9px; left: 15px; font-size: 11px; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: #8A8071;">ZIP code</label>'
        '\n            <input id="si-hero-zip" inputmode="numeric" autocomplete="postal-code" maxlength="5" value="{{ heroZip }}" sc-camel-on-change="{{ onHeroZip }}" style="width: 100%; font-family: inherit; font-size: 16px; font-weight: 500; color: #272019; border: 1px solid {{ heroZipBd }}; background: #FCF8F1; border-radius: 12px; padding: 27px 15px 11px;">'
        '\n            <span style="display: {{ heroZipErr }}; color: #C0492F; font-size: 12.5px; margin-top: 6px; font-weight: 600;">Enter a 5-digit ZIP code.</span>'
        '\n          </div>')
    # hero card: swap the ZIP + sauna-type row for the question and a ZIP field
    rep_re(r'(<div style="margin-top: 30px; background: #(?:FFFDF9|FFFFFF);[^"]*">)\s*<div style="display: flex; gap: 10px;">.*?</sc-raw-select>\s*</div>\s*</div>',
           lambda m: m.group(1) + fields)
    rep_re(r'(sc-camel-on-click="\{\{ openModal \}\}"[^>]*>)\s*Get matched with installers', lambda m: m.group(1) + "\n            Get free quotes")
    rep('heroZip: "", heroType: "",', 'heroZip: "", heroType: "", heroBuy: "", heroBuyMiss: false, heroZipMiss: false,')
    rep_re(r'openModal: \(\) => this\.setState\(\{\s*modalOpen: true,.*?errEmail: false\s*\}\),',
           lambda m: ('openModal: () => {\n'
                      '        const zip = (this.state.heroZip || "").trim(), buy = this.state.heroBuy;\n'
                      '        const heroZipMiss = !/^\\d{5}$/.test(zip), heroBuyMiss = !buy;\n'
                      '        if (heroZipMiss || heroBuyMiss) {\n'
                      '          this.setState({ heroZipMiss, heroBuyMiss });\n'
                      '          if (typeof window !== "undefined" && window.scrollY > 300) window.scrollTo({ top: 0, behavior: "smooth" });\n'
                      '          return;\n'
                      '        }\n'
                      '        window.location.href = "/list-project?zip=" + zip + "&purchased=" + buy;\n'
                      '      },'))
    rep('onHeroZip: e => this.setState({ heroZip: this.digits(e.target.value) }),',
        'onHeroZip: e => this.setState({ heroZip: this.digits(e.target.value), heroZipMiss: false }),\n'
        '      heroBuyOpts: ' + OPTS_JS + '.map(([v, label]) => { const on = s.heroBuy === v; return { label, ' + TILE_STYLE_JS + ', pick: () => this.setState({ heroBuy: v, heroBuyMiss: false }) }; }),\n'
        '      heroBuyErr: s.heroBuyMiss ? "block" : "none",\n'
        '      heroZipErr: s.heroZipMiss ? "block" : "none",\n'
        '      heroZipBd: s.heroZipMiss ? "#C0492F" : "#D8C8AF",')

if kind == "homeowner" and "purchasedOpts" not in t:
    block = (
        '<fieldset style="border: 0; margin: 0 0 26px; padding: 0; min-width: 0;">'
        '\n                  <legend style="font-size: 13.5px; font-weight: 600; color: #272019; padding: 0; margin-bottom: 9px;">Have you purchased a sauna?<span style="color: #C0492F; font-weight: 700;"> *</span></legend>'
        '\n                  <div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; max-width: 520px;">'
        '\n                    <sc-for list="{{ purchasedOpts }}" as="o" hint-placeholder-count="3">' + TILE + '</sc-for>'
        '\n                  </div>'
        '\n                  <span style="display: {{ purchasedErr }}; color: #C0492F; font-size: 12.5px; margin-top: 6px; font-weight: 600;">{{ purchasedMsg }}</span>'
        '\n                </fieldset>'
        '\n                ')
    rep_re(r'(<div data-m="pad2" style="background: #(?:FFFDF9|FFFFFF); border: 1px solid #(?:E4D8C5|DBE2EA); border-radius: 22px; padding: 30px;[^"]*">\s*)(<div style="max-width: 300px;">\s*<label[^>]*>Install date)',
           lambda m: m.group(1) + block + m.group(2))
    rep('notes: "", city: "", pzip: "",', 'notes: "", city: "", pzip: "", purchased: "",')
    rep('if (!s.make) err.make = "Choose a sauna brand.";\n    if (!s.model) err.model = "Choose a model.";',
        'if (!s.purchased) err.purchased = "Tell us whether you\'ve bought your sauna yet.";\n'
        '    if (!s.make && s.purchased !== "not_yet") err.make = "Choose a sauna brand.";\n'
        '    if (!s.model && s.purchased !== "not_yet") err.model = "Choose a model.";')
    rep('const f = { type: s.type, make: s.make,', 'const f = { purchased: s.purchased, type: s.type, make: s.make,')
    rep('notes: p.notes || "", city: p.city || "", pzip: p.zip || "",', 'notes: p.notes || "", city: p.city || "", pzip: p.zip || "", purchased: p.sauna_purchased || "",')
    rep('isProject: s.step === 1,',
        'isProject: s.step === 1,\n'
        '      purchasedOpts: ' + OPTS_JS + '.map(([v, label]) => { const on = s.purchased === v; return { label, ' + TILE_STYLE_JS + ', pick: () => this.setState(st => ({ purchased: v, err: Object.assign({}, st.err, { purchased: null }) })) }; }),\n'
        '      purchasedErr: s.err.purchased ? "block" : "none",\n'
        '      purchasedMsg: s.err.purchased || "",')
    # arriving from the homepage form: ?zip=12345&purchased=here|on_the_way|not_yet
    rep('  componentDidMount() {\n',
        '  componentDidMount() {\n'
        '    try {\n'
        '      const q = new URLSearchParams(window.location.search), z = q.get("zip") || "", b = q.get("purchased") || "", patch = {};\n'
        '      if (/^\\d{5}$/.test(z)) { patch.zip = z; patch.pzip = z; }\n'
        '      if (["here", "on_the_way", "not_yet"].indexOf(b) !== -1) patch.purchased = b;\n'
        '      if (Object.keys(patch).length) this.setState(patch);\n'
        '    } catch (e) {}\n')

open(dst, "w", encoding="utf-8").write(t)
if misses:
    sys.exit("MISSES:\n  " + "\n  ".join(misses))
print(kind, "purchase question wired")
