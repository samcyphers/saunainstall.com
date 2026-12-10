#!/usr/bin/env python3
"""Owner flow: list a project with just an email (no account); create the account only to hire.

New order: project details -> "Where should we send your proposals?" (name, email, optional phone)
-> "Check your email" (the emailed link confirms the email, posts the project and opens the proposals).
From the link, Hire (or Edit) asks for a password and creates the account (SI.guestRegister), then hires.
Logging in takes over guest listings made with the same email (SI.claimGuest).
The login page gets "Listed without an account? Email me my link".

Needs js/si.js guest* functions and the Supabase function `guest`. Idempotent.
Usage: python3 tools/wire-guest.py in.tpl.html out.tpl.html
"""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
misses = []

if "acctMode" in t:
    open(dst, "w", encoding="utf-8").write(t)
    print("wire-guest: already wired")
    sys.exit(0)


def rep(old, new, label, count=1):
    global t
    if old not in t:
        misses.append(label)
        return
    t = t.replace(old, new, count)


def rep_re(pat, new, label, flags=0):
    global t
    t2, n = re.subn(pat, new, t, count=1, flags=flags)
    if not n:
        misses.append(label)
    t = t2


js_at = t.find("class Component")
mark, logic = t[:js_at], t[js_at:]

# ---------------- markup ----------------
def mrep(old, new, label):
    global mark
    if old not in mark:
        misses.append(label)
        return
    mark = mark.replace(old, new, 1)


a = mark.find('sc-if value="{{ isAccount }}"')
b = mark.find("</sc-if>", a)
acct = mark[a:b] if a >= 0 and b > a else ""
if not acct:
    misses.append("account step block")
else:
    acct2 = acct
    acct2 = re.sub(r"<h1([^>]*)>Create your account to list a project\.</h1>", r"<h1\1>{{ acctH1 }}</h1>", acct2, count=1)
    acct2 = re.sub(r"(</h1>\s*<p[^>]*>)Your account is where proposals from installers arrive\. Free for homeowners, always\.</p>", r"\1{{ acctIntro }}</p>", acct2, count=1)
    acct2 = re.sub(r"Last name<span[^>]*> \*</span>", 'Last name<span style="color: {{ optFg }}; font-weight: 700;">{{ lastStar }}</span>', acct2, count=1)
    acct2 = re.sub(r"Phone number<span[^>]*> \*</span>", 'Phone number<span style="color: {{ optFg }}; font-weight: 700;">{{ phoneStar }}</span>', acct2, count=1)
    i = acct2.find("Create a password")
    j = acct2.rfind('<div style="margin-top: 16px;">', 0, i)
    if i > 0 and j > 0:
        acct2 = acct2[:j] + '<div style="margin-top: 16px; display: {{ passDisplay }};">' + acct2[j + len('<div style="margin-top: 16px;">'):]
    else:
        misses.append("password wrapper")
    i = acct2.find("ZIP code<span")
    j = acct2.rfind("<div>", 0, i)
    if i > 0 and j > 0:
        acct2 = acct2[:j] + '<div style="display: {{ zipDisplay }};">' + acct2[j + 5:]
    else:
        misses.append("zip wrapper")
    acct2 = re.sub(r"\n\s*Create account &amp; continue\n\s*</button>", "\n              {{ acctBtn }}\n            </button>", acct2, count=1)
    fine = "You pay only your installer's price.</p>"
    if fine in acct2:
        acct2 = acct2.replace(fine, fine + '\n            <button type="button" sc-camel-on-click="{{ acctBack }}" style="display: block; margin: 12px auto 0; background: none; border: 0; padding: 6px; font-family: inherit; font-size: 14px; font-weight: 600; color: #1D4F7C; text-decoration: underline; text-underline-offset: 3px; cursor: pointer;">{{ acctBackLabel }}</button>', 1)
    else:
        misses.append("account fine print")
    for k in ["{{ acctH1 }}", "{{ acctIntro }}", "{{ lastStar }}", "{{ phoneStar }}", "{{ acctBtn }}"]:
        if k not in acct2:
            misses.append("account " + k)
    mark = mark[:a] + acct2 + mark[b:]

# Project step sidebar: "Listing as" card only when logged in; honest timing
i = mark.find(">Listing as</div>")
j = mark.rfind('<div style="background: #FFFFFF; border: 1px solid #DBE2EA; border-radius: 22px; padding: 22px;">', 0, i)
if i > 0 and j > 0:
    mark = mark[:j] + '<div style="background: #FFFFFF; border: 1px solid #DBE2EA; border-radius: 22px; padding: 22px; display: {{ listingAsDisplay }};">' + mark[j + len('<div style="background: #FFFFFF; border: 1px solid #DBE2EA; border-radius: 22px; padding: 22px;">'):]
else:
    misses.append("listing-as card")
mark = re.sub(r"[^<>]*usually within 48 hours\.", "Fixed-price proposals arrive by email.", mark, count=1)
mark = mark.replace("Compare fixed-price proposals from verified installers near you.", "Compare fixed-price proposals from installers near you.", 1)
mark = mark.replace("Visible only to verified installers in your ZIP.", "Installers near you can see it and send proposals.", 1)

# Thank-you step
a = mark.find('sc-if value="{{ isThanks }}"')
b = mark.find("</sc-if>", a)
th = mark[a:b] if a >= 0 and b > a else ""
if not th:
    misses.append("thanks block")
else:
    th2 = re.sub(r"(<h1[^>]*>)Thank you — your project is live\.</h1>", r"\1{{ thanksH1 }}</h1>", th, count=1)
    th2 = re.sub(r"(</h1>\s*<p[^>]*>)A contractor proposal will be along soon\.[^<]*</p>", r"\1{{ thanksIntro }}</p>", th2, count=1)
    th2 = re.sub(r"Project \{\{ projectId \}\} · proposals will be emailed to \{\{ emailVal \}\}", "{{ thanksLine }}", th2, count=1)
    i = th2.find(">Need to change something?</div>")
    j = th2.rfind("<div", 0, th2.rfind("<div", 0, i))
    if i > 0 and j > 0:
        k = th2.find(">", j)
        tag = th2[j:k]
        if 'style="' in tag:
            tag = tag.replace('style="', 'style="display: {{ thanksManageDisplay }}; ', 1)
        else:
            tag = tag + ' style="display: {{ thanksManageDisplay }};"'
        th2 = th2[:j] + tag + th2[k:]
    else:
        misses.append("thanks manage panel")
    for k in ["{{ thanksH1 }}", "{{ thanksIntro }}", "{{ thanksLine }}", "{{ thanksManageDisplay }}"]:
        if k not in th2:
            misses.append("thanks " + k)
    mark = mark[:a] + th2 + mark[b:]

# Login step: email me my link
forgot = '>Forgot password?</a>'
if forgot in mark:
    mark = mark.replace(forgot, forgot +
        '\n              <button type="button" sc-camel-on-click="{{ sendLinks }}" style="display: block; margin-top: 8px; background: none; border: 0; padding: 0; font-family: inherit; font-size: 13.5px; font-weight: 600; color: #1D4F7C; text-decoration: underline; text-underline-offset: 3px; cursor: pointer; text-align: left;">Listed a project with just your email? Email me my link</button>'
        '\n              <span style="display: {{ linkMsgDisplay }}; margin-top: 6px; font-size: 13px; color: #3E7A4E; font-weight: 600;">{{ linkMsg }}</span>', 1)
else:
    misses.append("login forgot link")

# ---------------- logic ----------------
def lrep(old, new, label):
    global logic
    if old not in logic:
        misses.append(label)
        return
    logic = logic.replace(old, new, 1)


lrep("      step: map[props.startStep] ?? 0,", "      step: (map[props.startStep] ?? 0) || 1,", "constructor step")
lrep("      err: {}\n    };\n  }", '      guest: false, guestToken: null, guestSent: false, acctMode: "guest", pendingBid: null, linkMsg: "",\n      err: {}\n    };\n  }', "constructor state")

lrep('''      SI.session().then(sess => sess && SI.me()).then(m => {
        if (!m || !m.profile || m.profile.role !== "owner") return;
        this.applyMe(m);
        return this.loadDash();
      }).catch(() => {});''', '''      let tok = ""; try { tok = new URLSearchParams(window.location.search).get("p") || ""; } catch (e) {}
      SI.session().then(sess => sess && SI.me()).then(m => {
        if (m && m.profile && m.profile.role === "owner") { this.applyMe(m); return SI.claimGuest().catch(() => 0).then(() => this.loadDash()); }
        if (tok) return this.loadGuest(tok);
      }).catch(() => {});''', "mount session")

# split loadDash's setState into applyProject(r, goTo)
m = re.search(r"      const p = r\.project, props = r\.proposals;\n      this\.setState\(\{\n(.*?)\n        step: goTo === undefined \? 4 : goTo\n      \}\);", logic, re.S)
if not m:
    misses.append("loadDash body")
else:
    body = m.group(0).replace("      const p = r.project", "    const p = r.project").replace("\n      this.setState({", "\n    this.setState({")
    logic = logic.replace(m.group(0), "      this.applyProject(r, goTo);", 1)
    methods = '''
  applyProject(r, goTo) {
''' + body + '''
  }

  // Project opened from the emailed link (listed without an account)
  loadGuest(token) {
    this.setState({ busy: true });
    return SI.guestView(token).then(r => {
      if (r.claimed) { this.setState({ busy: false, step: 3, loginEmail: r.email, err: { loginPass: "This project is in your account now. Log in to see it." } }); return; }
      const g = r.guest || {};
      this.setState(st => ({ guest: true, guestToken: token, guestSent: false, projects: [], email: g.email || st.email, first: st.first || g.first || "", last: st.last || g.last || "", phone: st.phone || g.phone || "" }));
      this.applyProject(r, 4);
    }).catch(e => this.setState({ busy: false, step: 3, err: { loginPass: SI.friendly(e) } }));
  }

  actGuest(promise) {
    this.setState({ busy: true });
    return promise.then(() => this.loadGuest(this.state.guestToken)).catch(e => { this.setState({ busy: false }); alert(SI.friendly(e)); });
  }

  // Hiring (or editing) needs an account: ask for a password on the details step
  startHire(bidId) {
    this.setState({ step: 0, acctMode: bidId ? "hire" : "manage", pendingBid: bidId || null, pass: "", err: {} });
    window.scrollTo(0, 0);
  }

  projectForm() {
    const s = this.state;
    return { purchased: s.purchased, type: s.type, make: s.make, model: s.model, seats: s.seats, power: s.power, elec: s.elec, date: s.date, notes: s.notes.trim(), city: s.city.trim(), pzip: s.pzip.trim() };
  }
'''
    lrep("\n  act(promise) {", methods + "\n  act(promise) {", "insert guest methods")

lrep("        accept: () => this.act(SI.acceptBid(p.id)),", "        accept: () => s.guest ? this.startHire(p.id) : this.act(SI.acceptBid(p.id)),", "dash accept")
lrep("        decline: () => this.act(SI.declineBid(p.id)),", "        decline: () => s.guest ? this.actGuest(SI.guestDecline(s.guestToken, p.id)) : this.act(SI.declineBid(p.id)),", "dash decline")
lrep('sub: "from verified installers"', 'sub: "from installers near you"', "dash stat sub")
lrep('["Project posted", "Live to verified installers in your ZIP."]', '["Project posted", "Live to installers near your ZIP."]', "dash stage 1")

# login: take over guest listings, finish a pending hire
lrep('''        this.applyMe(m);
        return this.loadDash();
      })
      .then(() => { this.setState({ err: {}, loginPass: "" }); window.scrollTo(0, 0); })''', '''        this.applyMe(m);
        const bid = this.state.pendingBid;
        return SI.claimGuest().catch(() => 0)
          .then(() => bid ? SI.acceptBid(bid).catch(() => {}) : null)
          .then(() => { this.setState({ guest: false, guestToken: null, pendingBid: null }); return this.loadDash(undefined, this.state.projectId); });
      })
      .then(() => { this.setState({ err: {}, loginPass: "" }); window.scrollTo(0, 0); })''', "submitLogin claim")

# details step: guest listing or account to hire
m = re.search(r"  submitAccount = \(\) => \{.*?\n  \};\n", logic, re.S)
if not m:
    misses.append("submitAccount")
else:
    logic = logic.replace(m.group(0), '''  submitAccount = () => {
    const s = this.state, err = {}, hire = s.guest && s.acctMode !== "guest";
    if (!s.first.trim()) err.first = "Enter your first name.";
    if (hire && !s.last.trim()) err.last = "Enter your last name.";
    if (!hire && !/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(s.email.trim())) err.email = "Enter a valid email address.";
    const digits = s.phone.replace(/\\D/g, "").length;
    if (hire ? digits < 10 : (digits > 0 && digits < 10)) err.phone = hire ? "Enter a 10-digit phone number so your installer can reach you." : "Enter a 10-digit phone number, or leave it blank.";
    if (hire && s.pass.length < 8) err.pass = "Use at least 8 characters.";
    if (Object.keys(err).length) { this.setState({ err }); return; }
    if (s.busy) return;
    this.setState({ busy: true });
    const contact = { email: s.email.trim(), first: s.first.trim(), last: s.last.trim(), phone: s.phone.trim() };
    if (!hire) {
      SI.guestList(this.projectForm(), contact)
        .then(() => { this.setState({ busy: false, err: {}, step: 2, guestSent: true }); window.scrollTo(0, 0); })
        .catch(e => this.setState({ busy: false, err: { email: SI.friendly(e) } }));
      return;
    }
    const bid = s.pendingBid, id = s.projectId;
    SI.guestRegister(s.guestToken, s.pass, contact)
      .then(r => {
        if (r.exists) { this.setState({ busy: false, step: 3, loginEmail: r.email, pass: "", err: { loginPass: "You already have an account with " + r.email + ". Log in to continue." } }); window.scrollTo(0, 0); return; }
        return SI.signIn(r.email, s.pass).then(() => SI.me()).then(m => { this.applyMe(m); return bid ? SI.acceptBid(bid) : null; })
          .then(() => { this.setState({ guest: false, guestToken: null, pendingBid: null, pass: "", err: {} }); return this.loadDash(bid ? 4 : 1, id); })
          .then(() => { if (!bid) this.setState({ editing: true, confirm: true }); window.scrollTo(0, 0); });
      })
      .catch(e => this.setState({ busy: false, err: { pass: SI.friendly(e) } }));
  };
''', 1)

lrep('''    if (!s.confirm) err.confirm = "Please confirm your city and ZIP.";
    if (Object.keys(err).length) { this.setState({ err }); return; }
    if (s.busy) return;''', '''    if (!s.confirm) err.confirm = "Please confirm your city and ZIP.";
    if (Object.keys(err).length) { this.setState({ err }); return; }
    if (s.busy) return;
    // No account: ask where to send proposals next
    if (!s.loggedIn && !s.editing) { this.setState({ step: 0, acctMode: "guest", err: {} }); window.scrollTo(0, 0); return; }''', "submitProject guest")

# rail: Project -> Your details -> Proposals
lrep('const railDefs = [["1", "Account"], ["2", "Project"], ["3", "Proposals"]];',
     'const railDefs = [["1", "Project"], ["2", "Details"], ["3", "Proposals"]];\n    const pos = s.step === 1 ? 0 : s.step === 0 ? 1 : 2;', "rail defs")
m = re.search(r"const rail = railDefs\.map\(\(\[num, label\], i\) => \{.*?\n    \}\);", logic, re.S)
if m:
    blk = m.group(0).replace("const done = i < s.step, active = i === s.step;", "const done = i < pos, active = i === pos;").replace("line: i < s.step ?", "line: i < pos ?")
    logic = logic.replace(m.group(0), blk, 1)
else:
    misses.append("rail map")

lrep('["Project posted", "Your specs and site details are live to verified installers near you.", 0]',
     '["Project posted", "Your specs and site details are live to installers near you.", 0]', "thanks stage 1")
lrep('["Proposals arriving", "Installers review your project and send fixed-price proposals by email.", 1],', '["Proposals arriving", "Installers review your project and send fixed-price proposals by email.", 1],', "thanks stage 2")
lrep("    const current = 1;\n", '    if (s.guestSent) stageDefs[0] = ["Confirm your email", "Open the link we emailed you and your project goes live to installers near you.", 0];\n    const current = s.guestSent ? 0 : 1;\n', "thanks current")

lrep('railDisplay: s.step > 2 ? "none" : "flex",', 'railDisplay: s.step > 2 || (s.step === 0 && s.guest && s.acctMode !== "guest") ? "none" : "flex",', "rail display")
lrep('        else this.setState({ step: 0, err: {} });',
     '        else this.setState({ step: 1, err: {}, editing: false, acctMode: "guest", date: "", type: "", make: "", model: "", power: "", elec: false, seats: "", notes: "", city: "", pzip: s.pzip || s.zip || "", confirm: false });', "goAccount")
lrep("      backToAccount: () => this.setState({ step: 0 }),",
     '      backToAccount: () => { if (s.editing && s.projectId) { this.setState({ step: 4, editing: false }); window.scrollTo(0, 0); return; } if (s.loggedIn) { this.setState({ busy: true }); this.loadDash(4).catch(() => this.setState({ busy: false, step: 4 })); return; } if (s.guest) { this.setState({ step: 4 }); return; } window.location.href = "/"; },', "backToAccount")
lrep("      editProject: () => { this.setState({ step: 1, editing: true, confirm: true }); window.scrollTo(0, 0); },",
     "      editProject: () => { if (s.guest) { this.startHire(null); return; } this.setState({ step: 1, editing: true, confirm: true }); window.scrollTo(0, 0); },", "editProject")

extra = '''      acctH1: s.guest && s.acctMode === "hire" ? "Create your free account to hire." : s.guest && s.acctMode === "manage" ? "Create your free account to manage your project." : "Where should we send your proposals?",
      acctIntro: s.guest && s.acctMode !== "guest" ? "Set a password for " + s.email + " so you can pay your installer and track the job. Your proposals stay right where they are."
        : "No account or password needed. We'll email you a link to confirm and post your project. The same link shows your proposals.",
      acctBtn: s.busy ? "One moment…" : s.guest && s.acctMode === "hire" ? "Create account & hire" : s.guest && s.acctMode === "manage" ? "Create account & continue" : "Post my project",
      passDisplay: s.guest && s.acctMode !== "guest" ? "block" : "none",
      zipDisplay: "none",
      lastStar: s.guest && s.acctMode !== "guest" ? " *" : " (optional)",
      phoneStar: s.guest && s.acctMode !== "guest" ? " *" : " (optional)",
      optFg: s.guest && s.acctMode !== "guest" ? "#C0492F" : "#7B8595",
      acctBackLabel: s.guest && s.acctMode !== "guest" ? "Back to my proposals" : "Back to project details",
      acctBack: () => { this.setState({ step: s.guest && s.acctMode !== "guest" ? 4 : 1, err: {}, pendingBid: null }); window.scrollTo(0, 0); },
      listingAsDisplay: s.loggedIn ? "block" : "none",
      thanksH1: s.guestSent ? "Check your email to post your project." : "Thank you, your project is live.",
      thanksIntro: s.guestSent ? "We sent a link to " + s.email + ". Open it to confirm your email and your project goes live to installers near " + [s.city, s.pzip].filter(Boolean).join(" ") + ". Keep that email: the same link shows your proposals."
        : "Installers near " + [s.city, s.pzip].filter(Boolean).join(" ") + " can see your project now. Fixed-price proposals arrive by email.",
      thanksLine: s.guestSent ? "Didn't get it? Check your spam folder, or use \\"Email me my link\\" on the log-in page." : "Project #SI-" + String(s.projectId || "").slice(0, 8).toUpperCase() + " · proposals will be emailed to " + s.email,
      thanksManageDisplay: s.guestSent ? "none" : "block",
      linkMsg: s.linkMsg,
      linkMsgDisplay: s.linkMsg ? "block" : "none",
      sendLinks: () => {
        const em = s.loginEmail.trim();
        if (!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(em)) { this.setState({ err: { loginEmail: "Enter the email you listed with." }, linkMsg: "" }); return; }
        SI.guestLinks(em).then(() => this.setState({ err: {}, linkMsg: "If you listed a project with " + em + ", we just emailed your link." }))
          .catch(e => this.setState({ linkMsg: SI.friendly(e) }));
      },
'''
lrep("      isAccount: s.step === 0,", "      isAccount: s.step === 0,\n" + extra, "renderVals extras")

t = mark + logic
open(dst, "w", encoding="utf-8").write(t)
for m_ in misses:
    print("MISS:", m_)
print("wire-guest: done" + (" with %d miss(es)" % len(misses) if misses else ""))
