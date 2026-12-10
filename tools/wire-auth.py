#!/usr/bin/env python3
"""Adds a "Forgot password?" link under the password field on the login screens.
Run after wire-site.py.

Usage: python3 tools/wire-auth.py contractors|homeowner <in.html> <out.html>
"""
import sys

kind, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
t = open(src, encoding="utf-8").read()
role = {"contractors": "contractor", "homeowner": "owner"}[kind]

anchor = '<span style="display: {{ loginPassErr }}; color: #C0492F; font-size: 12.5px; margin-top: 6px; font-weight: 600;">{{ loginPassMsg }}</span>'
link = ('<a href="/reset-password?for=%s" style="display: inline-block; margin-top: 10px; font-size: 13.5px; '
        'font-weight: 600; color: #8A5424; text-decoration: underline; text-underline-offset: 3px;">Forgot password?</a>' % role)

if "/reset-password?for=" in t:
    print(kind, "already has the reset link")
elif t.count(anchor) != 1:
    sys.exit("MISS: login password error span found %dx (expected 1)" % t.count(anchor))
else:
    t = t.replace(anchor, anchor + "\n              " + link)
    print(kind, "reset link added")
open(dst, "w", encoding="utf-8").write(t)
