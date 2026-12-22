#!/usr/bin/env python3
"""Homepage below the hero (approved Dec 10, 2026; Resources cards added Dec 19, 2026).

Replaces everything from <section id="how"> to the end of </footer> in the
unpacked index template with honest Lake Night sections:
how it works, money held + guarantee, what we install, verified badges,
for installers, FAQ (<details>), final call to action, footer.
No made-up installers or reviews. Idempotent (re-runs replace the block).

Usage: python3 tools/wire-below.py in.tpl.html out.tpl.html
"""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
misses = []

PHONE = "(360) 797-9041"
TEL = "tel:+13607979041"


def svg(paths, size=26, color="#1D4F7C", sw=2):
    return ('<svg width="%d" height="%d" sc-camel-view-box="0 0 24 24" fill="none" stroke="%s" '
            'stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
            % (size, size, color, sw, paths))


def shield(size, fill="#1D4F7C", tick="#FFFFFF"):
    return ('<svg width="%d" height="%d" sc-camel-view-box="0 0 24 24" aria-hidden="true">'
            '<path d="M12 2.2l8 3v6.3c0 5.2-3.4 9.1-8 10.3-4.6-1.2-8-5.1-8-10.3V5.2z" fill="%s"></path>'
            '<path d="M8.2 12.2l2.6 2.6 5-5.2" fill="none" stroke="%s" stroke-width="2.4" '
            'stroke-linecap="round" stroke-linejoin="round"></path></svg>' % (size, size, fill, tick))


I_FORM = '<rect x="5" y="3" width="14" height="18" rx="2"></rect><path d="M9 8h6M9 12h6M9 16h4"></path>'
I_TAGS = '<path d="M4 6h16M4 12h10M4 18h7"></path><circle cx="18" cy="16" r="3"></circle>'
I_LOCK = '<rect x="4" y="11" width="16" height="10" rx="2"></rect><path d="M8 11V7.5a4 4 0 0 1 8 0V11"></path>'
I_CARD = '<rect x="3" y="6" width="18" height="12" rx="2"></rect><path d="M3 10h18"></path>'
I_STAR = '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"></path>'


def pill(text):
    return '<span class="sb-pill">%s%s</span>' % (shield(14), text)


STEPS = [
    ("1", I_FORM, "Tell us about your sauna",
     "Brand, model, where it's going and when you'd like it built. All it takes is your email, and it's free."),
    ("2", I_TAGS, "Get proposals from installers",
     "Installers near you send fixed-price proposals. Compare price, start date, reviews and verified badges."),
    ("3", I_LOCK, "Hire and pay safely",
     "Pay through saunainstall when you hire. We hold the money until you're happy with the install."),
]
HOLD = [
    (I_CARD, False, "You hire and pay", "Pay the accepted price by bank account or card. No fees for homeowners."),
    (I_LOCK, True, "We hold it", "The money stays with saunainstall while your sauna is installed."),
    (I_STAR, False, "You rate the job",
     "Your installer is paid when you rate the job, or 7 days after the install if you don't raise a problem."),
]
TYPES = [
    ("circle-full.jpg", "Barrel saunas", "Cradles, banding and roofing set for a level, leak-free build."),
    ("arch-full-quarter.jpg", "Outdoor cabins and pods", "Foundation, assembly and weatherproofing for year-round use."),
    ("show-full-assembly.jpg", "Indoor saunas", "Placement, venting and clearances in a basement, gym or spare room."),
    ("blue-full-assembly.jpg", "Infrared cabins", "Quick assembly and the right outlet or circuit for the heaters."),
]
FAQ = [
    ("Does it cost anything to get quotes?",
     "No. Listing your project and getting proposals is free for homeowners. You pay only the price you accept, with no added fees."),
    ("Do I need an account to list my project?",
     "No. List your project with just your email and we'll send you a link to see your proposals. You create an account only when you're ready to hire."),
    ("How does the 100% Satisfaction Guarantee work?",
     'If the install isn\'t done as agreed, tell us before the payment is released. We hold the payment and work with your installer to fix it. If it can\'t be fixed, you get a full refund. <a href="/terms#guarantee">Read the full guarantee</a>.'),
    ("How do I pay my installer?",
     "When you hire, you pay the accepted price through saunainstall by bank account or card. We hold it until you rate the job, or until 7 days after the install date if you don't raise a problem."),
    ("What do the Licensed, Insured and Bonded badges mean?",
     "Installers don't need a license to join, since many saunas are a simple assembly. Installers who send us a current license, proof of insurance or a bond get the matching badge once our staff check it. If your job needs new wiring or a permit, choose a Licensed installer."),
    ("What if I haven't bought my sauna yet?",
     "You can still list your project. Choose \"Not yet\" and skip the brand and model. Installers can give you a price range and advice before you buy."),
    ("Will my manufacturer warranty stay valid?",
     "That depends on your manufacturer. Some warranties ask for professional installation or for the manual to be followed exactly. Tell installers your brand and model, and check your warranty terms before you hire."),
    ("Do I have to accept a proposal?",
     "No. There's no obligation. Compare the proposals, ask questions, and hire only if one fits."),
]
RESOURCES = [
    ("resources-site-prep.jpg", "A cleared, level site with retaining walls, ready for a sauna",
     "How to Get Your Space Ready Before Your Sauna Arrives", "/resources/prepare-for-sauna-delivery"),
    ("resources-sauna-wiring.jpg", "Outdoor sauna with its heater control box wired on the wall",
     "What Electrical Work Does a Sauna Heater Need?", "/resources/sauna-heater-electrical"),
    ("resources-outdoor-cabin.jpg", "Finished outdoor cabin sauna with a glass front",
     "Indoor vs. Outdoor Saunas: What the Install Involves", "/resources/indoor-vs-outdoor-sauna-install"),
]
FOOT = [
    ("Homeowners", [("How it works", "#how"), ("List your project", "/list-project"), ("Questions", "#faq")]),
    ("Installers", [("Join as an installer", "/contractors"), ("Open projects", "/projects"),
                    ("Verified badges", "#badges"), ("Resources", "/resources")]),
    ("Company", [("Support", "/support"), ("Terms of Service", "/terms"), ("Privacy Policy", "/privacy"),
                 (PHONE, TEL)]),
]

steps = "".join(
    '<div class="sb-card sb-step"><div class="sb-step-top"><span class="sb-num">%s</span>'
    '<span class="sb-ic">%s</span></div><h3>%s</h3><p>%s</p></div>' % (n, svg(p), h, d)
    for n, p, h, d in STEPS)
hold = "".join(
    '<div class="sb-hold"><span class="sb-hold-ic%s">%s</span><h3>%s</h3><p>%s</p></div>'
    % (" sb-on" if on else "", svg(p, 24, "#121A26" if on else "#1D4F7C"), h, d)
    for p, on, h, d in HOLD)
types = "".join(
    '<div class="sb-card sb-type"><img src="/images/%s" alt="%s" loading="lazy"><div><h3>%s</h3><p>%s</p></div></div>'
    % (f, h, h, d) for f, h, d in TYPES)
res = "".join(
    '<a class="sb-card sb-type sb-res" href="%s"><img src="/images/%s" alt="%s" loading="lazy"><div><h3>%s</h3></div></a>'
    % (u, f, a, h) for f, a, h, u in RESOURCES)
faq = "".join(
    '<details class="sb-q"%s><summary>%s<span class="sb-pm" aria-hidden="true"></span></summary><p>%s</p></details>'
    % (" open" if i == 0 else "", q, a) for i, (q, a) in enumerate(FAQ))
foot = "".join(
    '<div class="sb-fcol"><strong>%s</strong>%s</div>'
    % (h, "".join('<a href="%s">%s</a>' % (u, l) for l, u in links)) for h, links in FOOT)

BLOCK = '''<!-- si-below:start -->
  <section id="how" class="sb-sec"><div class="sb-wrap">
    <h2 class="sb-h2 sb-narrow">Three steps to a finished sauna.</h2>
    <p class="sb-lead">No calling around. Tell us about your sauna once and installers come to you.</p>
    <div class="sb-grid3">%(steps)s</div>
  </div></section>

  <section id="why" class="sb-navy"><div class="sb-wrap sb-split">
    <div>
      <h2 class="sb-h2">Your money stays <span class="si-hl">protected</span> until the job is done.</h2>
      <div class="sb-grid3 sb-holds">%(hold)s</div>
    </div>
    <div class="sb-card sb-guar">%(shield)s
      <h3>100%% Satisfaction Guarantee</h3>
      <p>Not done as agreed? Tell us before the payment is released. We hold it and work with your installer to make it right, and if it can't be fixed, you get your money back.</p>
      <a href="/terms#guarantee">How the guarantee works</a>
    </div>
  </div></section>

  <section class="sb-sec"><div class="sb-wrap">
    <h2 class="sb-h2 sb-narrow">Whatever you ordered, there's an installer for it.</h2>
    <div class="sb-grid4">%(types)s</div>
  </div></section>

  <section id="badges" class="sb-sec sb-top0"><div class="sb-wrap sb-split sb-split-b">
    <div>
      <h2 class="sb-h2">Pick the right installer for your job.</h2>
      <p class="sb-body">Many kits, like a 2-person infrared cabin, are a simple assembly. Bigger builds with new wiring, a foundation or a permit need a licensed pro. Every proposal shows the credentials an installer has proven to us, so you can choose.</p>
      <ul class="sb-badges">
        <li>%(lic)s<span>We checked their contractor or electrical license.</span></li>
        <li>%(ins)s<span>They showed us current liability insurance.</span></li>
        <li>%(bond)s<span>They carry a surety bond.</span></li>
      </ul>
    </div>
    <div class="sb-card sb-ex" aria-label="Example proposal">
      <div class="sb-ex-k">Example proposal</div>
      <div class="sb-ex-top"><div><strong>Your installer's company</strong><span>Their city · reviews from past jobs</span></div>
        <div class="sb-ex-p"><b>$1,450</b><span>start in 6 days</span></div></div>
      <div class="sb-ex-pills">%(lic)s%(ins)s</div>
      <p>Their note to you about your sauna, the site and what's included.</p>
      <div class="sb-ex-btns"><span class="sb-ex-hire">Hire this installer</span><span class="sb-ex-no">Decline</span></div>
    </div>
  </div></section>

  <section id="contractors" class="sb-sec sb-top0"><div class="sb-wrap"><div class="sb-card sb-pro">
    <img src="/images/show-black-half-assembly.jpg" alt="A barrel sauna partly assembled" loading="lazy">
    <div class="sb-pro-in">
      <h2 class="sb-h2">Install saunas? Bid on every job near you.</h2>
      <p>$24.99 a month for unlimited bids, first month free. No per-lead fees, no commission. Get paid by bank transfer when the homeowner is happy.</p>
      <div class="sb-btns"><a class="sb-btn sb-blue" href="/contractors">Join as an installer</a><a class="sb-btn sb-line" href="/projects">See open projects</a></div>
    </div>
  </div></div></section>

  <section id="resources" class="sb-sec sb-top0"><div class="sb-wrap">
    <h2 class="sb-h2 sb-narrow">Resources</h2>
    <p class="sb-lead">Guides for getting your sauna ready, wired and built.</p>
    <div class="sb-grid3">%(res)s</div>
  </div></section>

  <section id="faq" class="sb-sec sb-top0"><div class="sb-wrap sb-faq">
    <div>
      <h2 class="sb-h2">Good to know before you start.</h2>
      <p class="sb-body">Still have a question? Call <a href="%(tel)s">%(phone)s</a> or email <a href="mailto:info@saunainstall.com">info@saunainstall.com</a>.</p>
    </div>
    <div class="sb-qs">%(faq)s</div>
  </div></section>

  <section class="sb-navy sb-final"><div class="sb-wrap">
    <h2 class="sb-h2">Ready for your sauna?</h2>
    <p>Get free quotes from installers near you. Your payment is held until the job is done.</p>
    <div class="sb-btns sb-center"><a class="sb-btn sb-orange" href="/list-project">Get free quotes</a><a class="sb-btn sb-ghost" href="%(tel)s">Call %(phone)s</a></div>
  </div></section>

  <footer class="sb-foot"><div class="sb-wrap">
    <div class="sb-fgrid">
      <div class="sb-fcol sb-fbrand"><a href="/" class="sb-logo"><span><i></i></span><b>sauna<em>install</em></b></a>
        <p>Professional nationwide sauna installation and assembly.</p></div>
      %(foot)s
    </div>
    <div class="sb-fbot"><span>© 2026 Sauna Install LLC</span><span>100%% Satisfaction Guarantee · Payment held until the job is done</span></div>
  </div></footer>
<!-- si-below:end -->''' % dict(steps=steps, hold=hold, types=types, res=res, faq=faq, foot=foot, shield=shield(56),
                             lic=pill("Licensed"), ins=pill("Insured"), bond=pill("Bonded"), tel=TEL, phone=PHONE)

NAVYBG = ("radial-gradient(700px 420px at 12% 0%,#1D4F7C 0%,rgba(29,79,124,0) 70%),"
          "radial-gradient(600px 360px at 90% 110%,rgba(240,138,60,.30) 0%,rgba(240,138,60,0) 70%),"
          "radial-gradient(rgba(255,255,255,.09) 1.2px,transparent 1.2px) 0 0/22px 22px,#0E2236")
CSS = ('<style id="si-below">'
       '.sb-sec{padding:96px 0;background:#F5F7FA;color:#121A26}.sb-top0{padding-top:0}'
       '.sb-wrap{max-width:1184px;margin:0 auto;padding:0 28px;box-sizing:border-box}'
       '.sb-h2{margin:0;font-size:44px;line-height:1.05;letter-spacing:-.035em;font-weight:800}.sb-narrow{max-width:760px}'
       '.sb-lead{margin:14px 0 0;font-size:19px;line-height:1.5;color:#576273;max-width:36em}'
       '.sb-body{margin:16px 0 0;font-size:18px;line-height:1.55;color:#2B3646}.sb-body a{color:#1D4F7C;font-weight:800}'
       '.sb-card{background:#FFFFFF;border:1px solid #DBE2EA;border-radius:22px;box-shadow:0 20px 44px -26px rgba(18,26,38,.35);box-sizing:border-box}'
       '.sb-grid3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin-top:40px}'
       '.sb-grid4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px;margin-top:40px}'
       '.sb-step{padding:28px;display:flex;flex-direction:column;gap:14px}.sb-step-top{display:flex;align-items:center;justify-content:space-between}'
       '.sb-num{font-size:56px;line-height:1;font-weight:800;letter-spacing:-.04em;color:#F08A3C}'
       '.sb-ic{width:52px;height:52px;border-radius:14px;background:#E6EDF5;display:flex;align-items:center;justify-content:center}'
       '.sb-card h3,.sb-hold h3{margin:0;font-size:21px;letter-spacing:-.02em;font-weight:800}'
       '.sb-card p{margin:0;font-size:16px;line-height:1.55;color:#576273}'
       '.sb-navy{background:' + NAVYBG + ';color:#FFFFFF;padding:96px 0}.sb-navy .sb-h2{color:#FFFFFF}'
       '.sb-split{display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:56px;align-items:center}'
       '.sb-holds{margin-top:44px;gap:28px}.sb-hold{display:flex;flex-direction:column;gap:12px}.sb-hold h3{color:#FFFFFF}'
       '.sb-hold p{margin:0;font-size:15.5px;line-height:1.55;color:#C9D8E8}'
       '.sb-hold-ic{width:56px;height:56px;border-radius:50%;background:#FFFFFF;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 24px -10px rgba(0,0,0,.5)}.sb-hold-ic.sb-on{background:#F08A3C}'
       '.sb-guar{padding:28px;border-top:6px solid #F08A3C;color:#121A26;display:flex;flex-direction:column;gap:14px;box-shadow:0 30px 70px -24px rgba(0,0,0,.6)}'
       '.sb-guar h3{font-size:26px;line-height:1.1}.sb-guar a{font-weight:800;color:#1D4F7C}'
       '.sb-type{overflow:hidden}.sb-type img{width:100%;height:230px;object-fit:cover;display:block}.sb-type div{padding:18px 20px 22px}'
       '.sb-res{text-decoration:none;color:inherit;display:block}.sb-res:hover h3{color:#1D4F7C}'
       '.sb-type h3{font-size:19px}.sb-type p{margin-top:6px;font-size:15px;line-height:1.5}'
       '.sb-split-b{grid-template-columns:minmax(0,1fr) 480px}'
       '.sb-pill{display:inline-flex;align-items:center;gap:5px;font-size:12.5px;font-weight:800;color:#1D4F7C;background:#E6EDF5;border:1px solid #C5D0DC;padding:4px 10px 4px 7px;border-radius:999px;white-space:nowrap}'
       '.sb-badges{list-style:none;margin:24px 0 0;padding:0;display:flex;flex-direction:column;gap:14px}'
       '.sb-badges li{display:flex;gap:12px;align-items:center;font-size:15.5px;color:#576273}.sb-badges .sb-pill{min-width:92px;box-sizing:border-box}'
       '.sb-ex{padding:24px;box-shadow:0 30px 60px -30px rgba(18,26,38,.45)}.sb-ex-k{font-size:13px;font-weight:700;color:#7B8595}'
       '.sb-ex-top{display:flex;justify-content:space-between;gap:16px;margin-top:10px;align-items:flex-start}'
       '.sb-ex-top strong{display:block;font-size:19px;font-weight:800}.sb-ex-top span{display:block;font-size:14px;color:#7B8595;margin-top:4px}'
       '.sb-ex-p{text-align:right}.sb-ex-p b{font-size:26px;font-weight:800;letter-spacing:-.02em}'
       '.sb-ex-pills{display:flex;gap:6px;flex-wrap:wrap;margin-top:12px}.sb-ex p{margin-top:14px;font-size:15px}'
       '.sb-ex-btns{display:flex;gap:10px;margin-top:18px}.sb-ex-btns span{height:48px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-weight:800}'
       '.sb-ex-hire{flex:1;background:#F08A3C;color:#121A26}.sb-ex-no{padding:0 18px;border:1px solid #C5D0DC;font-weight:700!important}'
       '.sb-pro{display:grid;grid-template-columns:520px minmax(0,1fr);overflow:hidden;border-radius:28px}'
       '.sb-pro img{width:100%;height:420px;object-fit:cover;display:block}'
       '.sb-pro-in{padding:48px;display:flex;flex-direction:column;gap:16px;justify-content:center}.sb-pro .sb-h2{font-size:38px}.sb-pro p{font-size:18px}'
       '.sb-btns{display:flex;gap:12px;flex-wrap:wrap;margin-top:6px}.sb-center{justify-content:center;margin-top:30px}'
       '.sb-btn{min-height:52px;padding:0 24px;border-radius:12px;display:inline-flex;align-items:center;justify-content:center;font-weight:800;font-size:16.5px;text-decoration:none;box-sizing:border-box}'
       '.sb-blue{background:#1D4F7C;color:#FFFFFF}.sb-blue:hover{background:#153B5E}'
       '.sb-line{border:1px solid #C5D0DC;color:#121A26;background:#FFFFFF}.sb-line:hover{background:#E6EDF5}'
       '.sb-orange{background:#F08A3C;color:#121A26;min-height:56px;font-size:18px;box-shadow:0 10px 24px -10px rgba(240,138,60,.9)}.sb-orange:hover{background:#F6A867}'
       '.sb-ghost{border:1px solid rgba(255,255,255,.4);color:#FFFFFF;min-height:56px}.sb-ghost:hover{background:rgba(255,255,255,.08)}'
       '.sb-faq{display:grid;grid-template-columns:380px minmax(0,1fr);gap:56px;align-items:start}'
       '.sb-qs{display:flex;flex-direction:column;gap:10px}'
       '.sb-q{background:#FFFFFF;border:1px solid #DBE2EA;border-radius:16px;padding:0 22px}.sb-q[open]{border-top:4px solid #F08A3C}'
       '.sb-q summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:62px;font-size:17px;font-weight:800;color:#121A26}'
       '.sb-q summary::-webkit-details-marker{display:none}'
       '.sb-pm{position:relative;width:20px;height:20px;flex:none}.sb-pm::before,.sb-pm::after{content:"";position:absolute;left:2px;right:2px;top:9px;height:2.4px;border-radius:2px;background:#F08A3C}'
       '.sb-pm::after{transform:rotate(90deg)}.sb-q[open] .sb-pm::after{display:none}'
       '.sb-q p{margin:0 0 20px;font-size:15.5px;line-height:1.55;color:#576273}.sb-q a{color:#1D4F7C;font-weight:800}'
       '.sb-final{text-align:center;padding:88px 0}.sb-final .sb-h2{font-size:52px}'
       '.sb-final p{margin:14px auto 0;font-size:19px;line-height:1.5;color:#C9D8E8;max-width:30em}'
       '.sb-foot{background:#0A1A2B;color:#C9D8E8;padding:56px 0 32px}'
       '.sb-fgrid{display:grid;grid-template-columns:1.3fr 1fr 1fr 1fr;gap:32px}'
       '.sb-fcol{display:flex;flex-direction:column;gap:12px}.sb-fcol strong{font-size:14px;color:#FFFFFF}'
       '.sb-fcol a{color:#C9D8E8;text-decoration:none;font-size:15px}.sb-fcol a:hover{color:#FFFFFF}'
       '.sb-fbrand p{margin:0;font-size:15px;line-height:1.55;max-width:22em}'
       '.sb-logo{display:flex;align-items:center;gap:10px}.sb-logo span{width:34px;height:34px;border-radius:9px;background:#F08A3C;display:grid;place-items:center}'
       '.sb-logo i{width:13px;height:13px;border:2.2px solid #121A26;transform:rotate(45deg);border-radius:2px;display:block}'
       '.sb-logo b{font-weight:800;font-size:20px;color:#FFFFFF!important;letter-spacing:-.03em}.sb-logo em{font-style:normal;color:#F2B07E}'
       '.sb-fbot{border-top:1px solid rgba(255,255,255,.1);margin-top:40px;padding-top:22px;display:flex;justify-content:space-between;gap:12px 24px;flex-wrap:wrap;font-size:14px}'
       '@media (max-width:1100px){.sb-split,.sb-split-b{grid-template-columns:1fr;gap:40px}.sb-guar{max-width:560px}.sb-ex{max-width:560px}'
       '.sb-grid4{grid-template-columns:repeat(2,minmax(0,1fr))}.sb-pro{grid-template-columns:1fr}.sb-pro img{height:320px}'
       '.sb-faq{grid-template-columns:1fr;gap:28px}.sb-fgrid{grid-template-columns:repeat(2,minmax(0,1fr))}}'
       '@media (max-width:760px){.sb-sec,.sb-navy{padding:60px 0}.sb-top0{padding-top:0}.sb-wrap{padding:0 16px}'
       '.sb-h2{font-size:32px}.sb-final .sb-h2{font-size:36px}.sb-pro .sb-h2{font-size:28px}.sb-lead{font-size:17px}.sb-body{font-size:16.5px}'
       '.sb-grid3{grid-template-columns:1fr;gap:14px;margin-top:28px}.sb-holds{gap:24px;margin-top:32px}'
       '.sb-grid4{grid-template-columns:1fr;gap:14px;margin-top:28px}.sb-type img{height:210px}'
       '.sb-step{padding:22px;gap:10px}.sb-num{font-size:44px}.sb-pro-in{padding:26px 22px}.sb-pro img{height:240px}'
       '.sb-badges li{align-items:flex-start;flex-direction:column;gap:6px}.sb-ex{padding:18px}'
       '.sb-q{padding:0 16px}.sb-q summary{font-size:16px;min-height:58px}'
       '.sb-btns .sb-btn{flex:1 1 100%}.sb-fgrid{grid-template-columns:1fr 1fr;gap:28px 20px}.sb-fbrand{grid-column:1/-1}'
       '.sb-fbot{flex-direction:column}}'
       '</style>')

# 1. CSS in <head>
if 'id="si-below"' in t:
    t = re.sub(r'<style id="si-below">.*?</style>', lambda m: CSS, t, count=1, flags=re.S)
elif "</head>" in t:
    t = t.replace("</head>", CSS + "\n</head>", 1)
else:
    misses.append("head: </head> not found")

# 2. Sections + footer
if "<!-- si-below:start -->" in t:
    t = re.sub(r"<!-- si-below:start -->.*?<!-- si-below:end -->", lambda m: BLOCK, t, count=1, flags=re.S)
else:
    a = t.find('<section id="how"')
    b = t.find("</footer>")
    if a < 0 or b < 0 or b < a:
        misses.append("below-the-fold: <section id=\"how\"> ... </footer> not found")
    else:
        t = t[:a] + BLOCK + t[b + len("</footer>"):]

open(dst, "w", encoding="utf-8").write(t)
for m in misses:
    print("MISS:", m)
print("wire-below: done" + (" with %d miss(es)" % len(misses) if misses else ""))
