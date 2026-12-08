#!/usr/bin/env python3
"""Site-wide design and navigation changes, applied on top of wire-backend.py and wire-payments.py.

Usage: python3 tools/wire-site.py contractors|homeowner|index <in.html> <out.html>

All pages:
  - no eyebrows (the small uppercase labels above headings, and "Step 1 of 3" labels); the "STEP 01-03" labels in How it works stay
  - no arrows inside calls to action
  - form fields start blank (no example placeholders)
  - "Resources" in the header (desktop and phone)
Contractors / homepage: links to the public open-projects list (/projects).
Homeowner: one account can list many projects, switch between them, and edit a project without creating a copy.
"""
import re
import sys

kind, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
t = open(src, encoding="utf-8").read()
misses = []


def rep(old, new, count=1):
    global t
    n = t.count(old)
    if n != count:
        misses.append(f"expected {count}x, found {n}x: {old[:90]!r}")
        return
    t = t.replace(old, new)


def rep_re(pattern, new, min_count=1, flags=re.S):
    global t
    t2, n = re.subn(pattern, new, t, flags=flags)
    if n < min_count:
        misses.append(f"regex matched {n}x (need {min_count}): {pattern[:90]!r}")
        return 0
    t = t2
    return n


# split markup from the component script so JS strings are never touched by the markup rules
cut = t.find('<script type="text/x-dc"')
markup, script = (t[:cut], t[cut:]) if cut != -1 else (t, "")


def mrep(old, new):
    global markup
    n = markup.count(old)
    if n != 1:
        misses.append(f"expected 1x, found {n}x: {old[:90]!r}")
        return
    markup = markup.replace(old, new)


def mrep_re(pattern, new, flags=re.S):
    global markup
    markup, n = re.subn(pattern, new, markup, flags=flags)
    return n


# ---------- eyebrows ----------
n_eyebrow = 0
# kicker labels with the little bar ("— HOW IT WORKS")
n_eyebrow += mrep_re(r'[ \t]*<span style="[^"]*letter-spacing: \.14em; text-transform: uppercase[^"]*">(?:<span style="[^"]*"></span>)?[^<]*</span>\s*\n', "")
# any other small uppercase label sitting directly on top of a heading ("STEP 1 OF 3", "BID PROCESS", "PROJECT PROCESS")
n_eyebrow += mrep_re(r'[ \t]*<(span|div|p) style="[^"]*text-transform: uppercase[^"]*">[^<]*</\1>\s*\n(?=\s*<h[123])', "")

# ---------- arrows in calls to action ----------
ARROW = r'(?:[^"]*l5 5-5 5|[^"]*l-5 5 5 5|M10 4v12M5 11l5 5 5-5)'
n_arrow = mrep_re(r'\s*<svg\b[^>]*>\s*<path d="' + ARROW + r'"[^>]*></path>\s*</svg>', "")
n_arrow += mrep_re(r'\s*(?:→|&rarr;)', "")

# ---------- blank form fields ----------
n_ph = mrep_re(r'\s+placeholder="[^"]*"', "")

# ---------- header: Resources ----------
NAVLINK = '<a href="/projects" style="font-size: 15.5px; font-weight: 500; color: #6B6253; white-space: nowrap;" style-hover="color: #272019;">Open projects</a>\n        ' + '<a href="/resources" style="font-size: 15.5px; font-weight: 500; color: #6B6253; white-space: nowrap;" style-hover="color: #272019;">Resources</a>'
n_nav = mrep_re(r'(<nav data-m="hide"[^>]*>.*?>For contractors</a>)(\s*\n\s*</nav>)', r'\1\n        ' + NAVLINK + r'\2')
mrep_re(r'(<nav data-m="hide" style="display: flex; align-items: center; gap: )22px;', r'\g<1>16px;')   # room for Open projects + Resources
n_mob = mrep_re(r'<details data-m="mshow" style="display: none; position: relative; margin-left: auto;">',
                '<a href="/resources" data-m="mshow" data-si-res="" style="display: none; margin-left: auto; padding: 10px 2px; font-size: 14.5px; font-weight: 600; color: #272019; white-space: nowrap;">Resources</a>\n      '
                '<details data-m="mshow" style="display: none; position: relative; margin-left: 4px;">')
PHONE_CSS = ('<style id="si-phone-header">@media (max-width:760px){header [data-m~="wrap"]{gap:8px!important;column-gap:8px!important}'
             'header details[data-m~="mshow"] summary{padding:0 10px!important}'
             # no room on a phone for Resources next to "My proposals / Log out", or on very narrow phones: it stays in the footer
             'header:has([data-si-added]) a[data-si-res]{display:none!important}}'
             '@media (max-width:359px){header a[data-si-res]{display:none!important}}'
             # narrow laptops/tablets: when the header wraps, keep the log-in buttons on the right
             '@media (min-width:761px){header [data-m~="wrap"] > div[data-m~="hide"]{margin-left:auto}}</style>')
if 'id="si-phone-header"' not in markup:
    i = markup.find('</style>')
    if i == -1:
        misses.append("phone header css: no <style> found")
    else:
        markup = markup[:i + 8] + PHONE_CSS + markup[i + 8:]
for name, n in [("header nav", n_nav), ("phone header", n_mob)]:
    if n != 1:
        misses.append(f"{name}: matched {n}x")

if kind == "index":
    mrep('<a href="/contractors" style="color: #CDA468; font-weight: 600; text-decoration: underline; text-underline-offset: 3px;">Join the network</a></p>',
        '<a href="/contractors" style="color: #CDA468; font-weight: 600; text-decoration: underline; text-underline-offset: 3px;">Join the network</a> or <a href="/projects" style="color: #CDA468; font-weight: 600; text-decoration: underline; text-underline-offset: 3px;">see open projects</a></p>')
    mrep('<a href="#contractors" style="font-size: 14.5px; color: #C2B49B;" style-hover="color: #FCF8F1;">Pro resources</a>',
        '<a href="/projects" style="font-size: 14.5px; color: #C2B49B;" style-hover="color: #FCF8F1;">Open projects</a>\n'
        '            <a href="/resources" style="font-size: 14.5px; color: #C2B49B;" style-hover="color: #FCF8F1;">Resources</a>')

if kind in ("contractors", "homeowner"):
    mrep('<a href="/support" style="color: #C2B49B;" style-hover="color: #FCF8F1;">Support</a>',
         '<a href="/resources" style="color: #C2B49B;" style-hover="color: #FCF8F1;">Resources</a>\n        <a href="/support" style="color: #C2B49B;" style-hover="color: #FCF8F1;">Support</a>')

if kind == "contractors":
    # hero: a prominent button to browse open projects before signing up
    n = mrep_re(r'(Cancel any time — no contract, no commission on your work</span></div>\s*</div>)',
                r'\1\n              <a href="/projects" style="margin-top: 28px; display: inline-flex; align-items: center; justify-content: center; font-family: inherit; font-size: 17px; font-weight: 700; border-radius: 11px; padding: 15px 26px; background: #E8B23A; color: #272019; min-height: 52px;" style-hover="background: #DBA32B; color: #272019;">See open projects</a>'
                r'\n              <p style="font-size: 14.5px; color: #C9BCA7; margin: 10px 0 0;">Browse current sauna projects for free. Sign up when you’re ready to bid.</p>')
    if n != 1:
        misses.append(f"contractor hero: browse button matched {n}x")

elif kind == "homeowner":
    # project switcher on the dashboard (shown when the account has more than one project)
    SWITCH = ('<div style="display: {{ projTabsDisplay }}; gap: 10px; margin-top: 26px; overflow-x: auto; padding-bottom: 4px; -webkit-overflow-scrolling: touch;">\n'
              '            <sc-for list="{{ projTabs }}" as="t" hint-placeholder-count="2">\n'
              '              <button type="button" sc-camel-on-click="{{ t.pick }}" style="flex: none; min-width: 200px; text-align: left; font-family: inherit; cursor: pointer; border-radius: 14px; padding: 12px 16px; border: 1.5px solid {{ t.bd }}; background: {{ t.bg }}; color: #272019;">\n'
              '                <div style="font-size: 15px; font-weight: 700;">{{ t.title }}</div>\n'
              '                <div style="font-size: 13.5px; color: #6B6253; margin-top: 3px;">{{ t.sub }}</div>\n'
              '              </button>\n'
              '            </sc-for>\n'
              '          </div>\n\n          ')
    n = mrep_re(r'(<div data-m="g2" style="display: grid; grid-template-columns: repeat\(4, 1fr\); gap: 16px; margin-top: 30px;">\s*<sc-for list="\{\{ stats \}\}")', SWITCH.replace('\\', '\\\\') + r'\1')
    if n != 1:
        misses.append(f"project switcher: matched {n}x")
    n = mrep_re(r'(\s*)Post project &amp; request proposals', r'\1{{ submitProjectLabel }}')
    if n != 1:
        misses.append(f"submit label: matched {n}x")

t = markup + script

if kind == "homeowner":
    rep('notes: "", city: "", pzip: "", confirm: false,', 'notes: "", city: "", pzip: "", confirm: false, projects: [], editing: false, loggedIn: false,')
    rep('this.setState(st => ({ first: p.first_name || st.first,', 'this.setState(st => ({ loggedIn: true, first: p.first_name || st.first,')
    rep('''  loadDash(goTo) {
    return SI.myProject().then(r => {''', '''  loadDash(goTo, id) {
    return Promise.all([SI.myProjects(), SI.myProject(id || this.state.projectId)]).then(([list, r]) => {
      this.setState({ projects: list || [] });''')
    rep('''    SI.createProject({ type: s.type, make: s.make, model: s.model, seats: s.seats, power: s.power, elec: s.elec, date: s.date, notes: s.notes.trim(), city: s.city.trim(), pzip: s.pzip.trim() })
      .then(p => { this.setState({ busy: false, err: {}, step: 2, projectId: p.id }); window.scrollTo(0, 0); })''',
        '''    const f = { type: s.type, make: s.make, model: s.model, seats: s.seats, power: s.power, elec: s.elec, date: s.date, notes: s.notes.trim(), city: s.city.trim(), pzip: s.pzip.trim() };
    (s.editing && s.projectId
      ? SI.updateProject(s.projectId, f).then(p => this.loadDash(4, p.id)).then(() => this.setState({ editing: false, err: {} }))
      : SI.createProject(f).then(p => this.setState({ busy: false, err: {}, step: 2, projectId: p.id, editing: false })))
      .then(() => window.scrollTo(0, 0))''')
    rep('''      goAccount: () => { this.setState({ step: 0, err: {} }); window.scrollTo(0, 0); },''',
        '''      goAccount: () => {
        // logged in: start a new, blank project on the same account; otherwise create an account first
        if (s.loggedIn) this.setState({ step: 1, err: {}, editing: false, date: "", type: "", make: "", model: "", power: "", elec: false, seats: "", notes: "", city: "", pzip: s.zip || "", confirm: false });
        else this.setState({ step: 0, err: {} });
        window.scrollTo(0, 0);
      },''')
    rep('''      editProject: () => { this.setState({ step: 1 }); window.scrollTo(0, 0); },''',
        '''      editProject: () => { this.setState({ step: 1, editing: true, confirm: true }); window.scrollTo(0, 0); },
      submitProjectLabel: s.editing ? "Save changes" : "Post project & request proposals",
      projTabsDisplay: (s.projects || []).length > 1 ? "flex" : "none",
      projTabs: (s.projects || []).map(p => {
        const on = p.id === s.projectId;
        const where = [p.city, p.zip].filter(Boolean).join(" ");
        const state = p.status === "awarded" ? "Installer hired" : p.status === "completed" ? "Completed"
          : (p.bid_count || 0) + ((p.bid_count || 0) === 1 ? " proposal" : " proposals");
        return {
          title: (p.model && p.model !== "Other / not listed" ? p.model : (p.sauna_type || "Sauna")),
          sub: [where, state].filter(Boolean).join(" · "),
          bg: on ? "#F4ECE0" : "#FFFDF9", bd: on ? "#8A5424" : "#E4D8C5",
          pick: () => { if (on) return; this.setState({ busy: true }); this.loadDash(4, p.id).then(() => window.scrollTo(0, 0)).catch(() => this.setState({ busy: false })); }
        };
      }),''')

open(dst, "w", encoding="utf-8").write(t)
print(f"{kind}: removed {n_eyebrow} eyebrows, {n_arrow} arrows, {n_ph} placeholders")
if misses:
    print("MISSES:")
    for m in misses:
        print("  -", m)
    sys.exit(1)
