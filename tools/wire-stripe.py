#!/usr/bin/env python3
""""Secure payments by Stripe" badge on the two payment steps only (Stripe's mark terms allow its marks only on the
parts of a site that use its services, such as checkout). Links to stripe.com as Stripe's terms ask.
Run after wire-purchase.py and before recolor.py.

Usage: python3 tools/wire-stripe.py contractors|homeowner <in.html> <out.html>
  contractors: membership payment step ("Start your free month")
  homeowner:   "Pay $X" box on the owner dashboard (pay the hired installer)
To use Stripe's official badge image instead, download it from stripe.com/newsroom/brand-assets into images/
and swap the badge markup for an <img> inside the same link.
"""
import re, sys

kind, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
t = open(src, encoding="utf-8").read()

LOCK = ('<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true" style="display: block; flex: none;"><rect x="4" y="11" width="16" height="10" rx="2"></rect>'
        '<path d="M8 11V7.5a4 4 0 0 1 8 0V11"></path></svg>')
BADGE = ('<a href="https://stripe.com" target="_blank" rel="noopener" data-si-stripe="" style="display: inline-flex; align-items: center; gap: 7px; '
         'border: 1px solid #D8C8AF; border-radius: 999px; padding: 6px 12px; font-size: 13px; font-weight: 600; color: #6B6253; '
         'background: #FCF8F1; text-decoration: none; white-space: nowrap;">' + LOCK + 'Secure payments by '
         '<b style="font-weight: 800; color: #635BFF; letter-spacing: -.01em;">Stripe</b></a>')

n = 0
if "data-si-stripe" not in t:
    if kind == "contractors":
        t, n = re.subn(r'<span([^>]*)>\s*<svg[^>]*>\s*<path d="M8 1l5 2v4c0 3\.5-2\.2 6\.2-5 7-2\.8-\.8-5-3\.5-5-7V3l5-2z"[^>]*></path>\s*</svg>\s*Secure checkout by Stripe\s*</span>',
                       BADGE, t, count=1)
    elif kind == "homeowner":
        t, n = re.subn(r'(<p[^>]*>)Secure checkout by Stripe\. (Your installer is confirmed)',
                       lambda m: '<div style="margin-top: 16px;">' + BADGE + '</div>' + m.group(1) + m.group(2), t, count=1)
    if n != 1:
        sys.exit("MISS: payment step text not found")
open(dst, "w", encoding="utf-8").write(t)
print(kind, "Stripe badge on the payment step")
