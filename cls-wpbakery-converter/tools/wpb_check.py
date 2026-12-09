#!/usr/bin/env python3
"""
Quality gate for CLS WPBakery output. Implements the checklist in
_skills/cls-wpbakery-converter.md and the coverage check in
_templates/wpbakery-rules.md section 9a.

Usage:
    python3 tools/wpb_check.py "working/wpbakery-output/MMYY - CLS - WPB - Slug.txt"

Exit code 0 = all checks pass, 1 = at least one failure.
"""
import re, sys

def main(path):
    raw=open(path).read()
    fails=[]
    def chk(name, ok, detail=""):
        print(f"{'PASS' if ok else 'FAIL'}  {name}{('  -> '+detail) if detail else ''}")
        if not ok: fails.append(name)

    # --- posting guide (rules section 11): one comment ending in the cut line ---
    CUT="CUT HERE: DELETE THIS LINE AND EVERYTHING ABOVE IT"
    has=raw.startswith("<!--") and CUT in raw
    chk("posting guide present at top", has)
    guide, s = (raw.split(CUT,1)[0], raw.split(CUT,1)[1].split("\n",1)[1]) if has else ("", raw)
    inner=guide[4:]
    chk("posting guide cannot break out", "--" not in inner and "[" not in inner and "]" not in inner and "<" not in inner)
    chk("posting guide complete", "MISSING" not in guide, ", ".join(re.findall(r'MISSING: add an? (.+?) row', guide)))
    chk("posting guide values have no leading spaces", not re.search(r'(?m)^[ \t]+\S', guide))

    # --- formatting: nothing raw may survive ---
    chk("no raw **bold**", "**" not in s)
    esc=re.findall(r'\\[!-/:-@\[-`{-~]', s)
    chk("no markdown backslash escapes (e.g. \\$)", not esc, f"{len(esc)} found" if esc else "")
    chk("no raw markdown links", not re.search(r'\[[^\]]+\]\(https?://', s))
    chk("no raw *italic*", not re.search(r'(?<![\[\w])\*[A-Za-z][^*\n]*\*', s))
    chk("no raw blockquote markers", not re.search(r'^\s*>\s', s, re.M))
    chk("no markdown bullet lines", not [l for l in s.split("\n") if re.match(r'^\s*([-•]|\*)\s', l)])

    # --- structure ---
    chk("single vc_row wrapper", s.count("[vc_row]")==1==s.count("[/vc_row]"))
    chk("no h2 tags in body", "<h2>" not in s)
    chk("metadata table stripped", "Focus keyphrase" not in s and "Meta title" not in s)
    chk("no inline svg", "<svg" not in s)

    anchors=set(re.findall(r'<a name="([^"]+)"></a>', s))
    toc=set(re.findall(r'<li><a href="#([^"]+)">', s))
    # A post with fewer than three sections has no TOC (rules section 3), so there is nothing to match.
    if '<div class="cls-toc">' in s:
        chk("TOC anchors match body anchors", anchors==toc, f"mismatch={anchors ^ toc or 'none'}")

    chk("opening separator css exact",
        '.vc_custom_1773174855904{margin-top: 35px !important;}' in s)
    if toc:
        chk("toc block css exact",
            '.vc_custom_1774892922005{background-color: #F0F0F0 !important;border-color: #76BC2100 !important;}' in s)
        chk("Key Takeaways is ul/li", '<div class="cls-takeaways">' in s and '<li>' in s)

    # --- site CSS classes (style.css, Katie Nov 2026): tables, stat cards, CTAs carry
    # classes, never inline styles, or the post drifts from the site's design ---
    chk("tables use cls-table classes, no inline styles",
        not re.search(r'<t[dh] style|<table class="cls-table" style|<table style', s)
        and s.count("<table")==s.count('<table class="cls-table">')+s.count('<table class="cls-stat-table">'))
    chk("every cls-table sits in cls-table-wrap", s.count('<table class="cls-table">')==s.count('<div class="cls-table-wrap">'))
    chk("table sources are cls-table-source, not <em>", not re.search(r'</table></div>\s*<em>Sources?:', s))
    boxes, links = len(re.findall(r'class="cls-cta-box[" ]', s)), s.count("utm_campaign=blog_cta")
    chk("every CTA is a cls-cta-box", boxes==links, f"{boxes} boxes / {links} CTA links")
    # Lists, boxes, chips, verdicts and CTA colours are classes since style.css v1.7 (2026-12-09).
    styled=re.findall(r'<(ul|ol|li|div|p|span|strong)\b[^>]*\sstyle=', s)
    chk("no inline styles on lists, boxes, CTAs", not styled, f"{len(styled)} inline style(s): {sorted(set(styled))}")

    # --- balanced markup ---
    for tag in ("div","li","ul","ol","p","blockquote"):
        chk(f"<{tag}> balanced", s.count(f"<{tag}")==s.count(f"</{tag}>"),
            f"{s.count(f'<{tag}')}/{s.count(f'</{tag}>')}")

    # --- FAQ ---
    tabs=re.findall(r'tab_id="([^"]+)"', s)
    if tabs:
        chk("tab ids distinct", len(tabs)==len(set(tabs)), f"{len(tabs)} sections")
        chk("tab id format", all(re.fullmatch(r'\d{13}-[0-9a-f]{8}-[0-9a-f]{4}', t) for t in tabs))

    # --- CTAs ---
    ctas=s.count("utm_campaign=blog_cta")
    chk("no raw markdown headings", not re.search(r'(?m)^\s*#{1,6}\s', s), "")
    chk("2-3 CTA blocks (Type A)", 2 <= ctas <= 3, f"found {ctas}")

    # --- coverage: every numbered section carries a visual element ---
    # Scan the whole document in order, not just vc_column_text blocks: images are
    # emitted as standalone [vc_single_image] shortcodes and blockquotes as their
    # own text blocks, so both sit outside the block that carries the <h3>.
    print("\nSection coverage:")
    MARKERS=[(r'<ul class="cls-list"', "list"), (r'<ol class="cls-list"', "ordered list"),
             (r'What to check</p>', "checklist box"), (r'class="cls-verdict"', "verdict bar"),
             (r'Where to start</p>', "action plan"), (r'<table', "table"),
             (r'\[vc_single_image|<img |IMAGE PLACEHOLDER', "image"), (r'<blockquote', "pull quote")]
    # Coverage applies to NUMBERED body sections only (wpbakery-rules.md 9a).
    # An unnumbered H2 such as a conclusion legitimately carries no visual element.
    hits=[(m.start(), "H3", m.group(1)) for m in re.finditer(r'<h3>([^<]+)</h3>', s)
          if re.match(r'\s*\d+\.', m.group(1))]
    for pat, name in MARKERS:
        hits += [(m.start(), "F", name) for m in re.finditer(pat, s)]
    hits.sort(key=lambda x: x[0])
    secs=[]
    for _, kind, val in hits:
        if kind == "H3": secs.append([val, []])
        elif secs and val not in secs[-1][1]: secs[-1][1].append(val)
    bare=[]
    for name, feats in secs:
        print(f"  {name[:52]:54} {', '.join(feats) or '(NONE)'}")
        if not feats: bare.append(name)
    chk("every numbered section has a visual element", not bare, ", ".join(bare))

    print(f"\n{'ALL CHECKS PASS' if not fails else str(len(fails))+' FAILED: '+', '.join(fails)}")
    return 1 if fails else 0

if __name__=="__main__":
    sys.exit(main(sys.argv[1]))
