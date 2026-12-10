#!/usr/bin/env python3
"""Page title, description and share-preview (Open Graph) tags for the design-tool bundles.
Run last, directly on the bundle file (it edits both the loader head and the page template head).

Usage: python3 tools/wire-seo.py index|contractors|homeowner <bundle.html>
"""
import json, re, sys
from html import escape

SITE = "https://www.saunainstall.com"
PAGES = {
    "index": ("/", "saunainstall · Find a vetted sauna installer",
              "Bought a sauna? List your project for free and get proposals from vetted local installers. Pay through saunainstall, release payment when the job is done."),
    "contractors": ("/contractors", "For sauna installers · saunainstall",
                    "Bid on unlimited sauna installation projects near you for $24.99 a month, first month free. No per-lead fees."),
    "homeowner": ("/list-project", "List your sauna project · saunainstall",
                  "Tell us about your sauna and get proposals from vetted local installers. Free for sauna owners."),
}
kind, path = sys.argv[1], sys.argv[2]
url, title, desc = PAGES[kind]
tags = "\n".join([
    '<title>%s</title>' % escape(title),
    '<meta name="description" content="%s">' % escape(desc),
    '<link rel="canonical" href="%s%s">' % (SITE, url),
    '<meta property="og:type" content="website">',
    '<meta property="og:site_name" content="saunainstall">',
    '<meta property="og:title" content="%s">' % escape(title),
    '<meta property="og:description" content="%s">' % escape(desc),
    '<meta property="og:url" content="%s%s">' % (SITE, url),
    '<meta property="og:image" content="%s/images/arch-full.jpg">' % SITE,
    '<meta name="twitter:card" content="summary_large_image">',
])
MARK_A, MARK_B = "<!-- si-seo -->", "<!-- /si-seo -->"
block = MARK_A + "\n" + tags + "\n" + MARK_B

def apply(html, where):
    html = re.sub(re.escape(MARK_A) + ".*?" + re.escape(MARK_B) + r"\n?", "", html, flags=re.S)
    html = re.sub(r"<title>[^<]*</title>\s*", "", html, count=1)
    m = re.search(r'<meta name="viewport"[^>]*>|<meta charset="utf-8">', html)
    if not m:
        sys.exit("MISS: no viewport/charset meta in " + where)
    return html[:m.end()] + "\n" + block + html[m.end():]

src = open(path, encoding="utf-8").read()
m = re.search(r'(<script type="__bundler/template"[^>]*>)(.*?)(</script>)', src, re.S)
tpl = apply(json.loads(m.group(2)), "template")
enc = json.dumps(tpl, ensure_ascii=False).replace("</", "<\\u002f")
src = src[:m.start(2)] + enc + src[m.end(2):]
head_end = src.index("<script type=\"__bundler/")
src = apply(src[:head_end], "loader") + src[head_end:]
open(path, "w", encoding="utf-8").write(src)
print(path, "SEO tags set:", title)
