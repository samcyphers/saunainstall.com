#!/usr/bin/env python3
"""Swap the site's color palette. Maps every current brand hex (and its rgba shadows) to a new palette.

Usage: python3 tools/recolor.py <palette> <in.html> <out.html>      palettes: pine, lake, ember
Run on bundles directly (colors inside the JSON template are plain text, so a straight swap works)
and on the plain pages (team, projects, resources, support, privacy, terms, reset-password).
"""
import re, sys

# role -> current hex values (warm wood/cream palette)
ROLES = {
    "ink": ["#272019"], "ink2": ["#3B3228", "#3E3326", "#4E4030"],
    "dark": ["#2A2219", "#352B20"], "darkest": ["#201912", "#221B14"],
    "primary": ["#8A5424"], "primaryHover": ["#6F421A"],
    "bg": ["#FCF8F1"], "card": ["#FFFDF9"], "tint": ["#F4ECE0", "#F1EBE4", "#EFE5D5"], "tint2": ["#EFE0CC", "#FBEFD9", "#F7EBD2"],
    "line": ["#F0E6D6"], "border": ["#E4D8C5"], "border2": ["#D8C8AF", "#E0CBA8"],
    "muted": ["#6B6253", "#8A7C64"], "muted2": ["#8A8071", "#A89C88", "#B6A88F"],
    "onDark": ["#C2B49B", "#C9BCA7"],
    "accent": ["#E8B23A", "#C7892E"], "accentSoft": ["#CDA468", "#B98B53", "#9A7A4E", "#E9CF9F"], "accentDeep": ["#B07C1E"],
}
PALETTES = {
    "pine": dict(ink="#15201B", ink2="#2E3A34", dark="#173027", darkest="#0F1F19", primary="#1F5A46", primaryHover="#164233",
                 bg="#F6F7F2", card="#FFFFFF", tint="#E8EFEA", tint2="#DCE8E0", line="#E6EBE6", border="#DCE3DC", border2="#C5D0C7",
                 muted="#56635C", muted2="#7D8882", onDark="#B5C4BB", accent="#E07A3F", accentSoft="#E3A57E", accentDeep="#B9592A",
                 shadow=(21, 32, 27)),
    "lake": dict(ink="#121A26", ink2="#2B3646", dark="#15263A", darkest="#0D1828", primary="#1D4F7C", primaryHover="#153B5E",
                 bg="#F5F7FA", card="#FFFFFF", tint="#E6EDF5", tint2="#D9E4F0", line="#E5EAF0", border="#DBE2EA", border2="#C5D0DC",
                 muted="#576273", muted2="#7B8595", onDark="#AFBFD2", accent="#F08A3C", accentSoft="#F2B07E", accentDeep="#C9661D",
                 shadow=(18, 26, 38)),
    "ember": dict(ink="#1B1A1C", ink2="#37343A", dark="#232126", darkest="#161518", primary="#B8432A", primaryHover="#923320",
                  bg="#F7F6F3", card="#FFFFFF", tint="#F3E9E5", tint2="#F0DFD8", line="#ECE8E3", border="#E3DED8", border2="#CFC8C0",
                  muted="#5D5A60", muted2="#85818A", onDark="#BDB8C2", accent="#F2B33D", accentSoft="#E8A48F", accentDeep="#C88A14",
                  shadow=(27, 26, 28)),
}

def recolor(text, pal):
    p = PALETTES[pal]
    table = {}
    for role, olds in ROLES.items():
        for o in olds:
            table[o.upper()] = p[role]
    text = re.sub(r"#[0-9A-Fa-f]{6}\b", lambda m: table.get(m.group(0).upper(), m.group(0)), text)
    r, g, b = p["shadow"]
    text = re.sub(r"rgba\(\s*42\s*,\s*34\s*,\s*25\s*,", "rgba(%d,%d,%d," % (r, g, b), text)
    rgb = lambda h: "%d,%d,%d" % tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    for old, role in [((252, 248, 241), "bg"), ((255, 253, 249), "card"), ((138, 84, 36), "primary"), ((33, 27, 20), "darkest")]:
        text = re.sub(r"rgba\(\s*%d\s*,\s*%d\s*,\s*%d\s*," % old, "rgba(%s," % rgb(p[role]), text)
    return text

if __name__ == "__main__":
    pal, src, dst = sys.argv[1:4]
    open(dst, "w", encoding="utf-8").write(recolor(open(src, encoding="utf-8").read(), pal))
    print(dst, "recolored:", pal)
