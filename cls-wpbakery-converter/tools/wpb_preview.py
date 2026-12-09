#!/usr/bin/env python3
"""Render a WPBakery .txt into a standalone HTML page for local eyeballing.
Applies a wpautop-like paragraph transform so the preview matches what WordPress does.
Usage: python3 tools/wpb_preview.py <in.txt> <out.html>"""
import re, sys, os

def autop(block):
    out=[]
    for para in re.split(r'\n{2,}', block.strip()):
        p=para.strip()
        if not p: continue
        if re.match(r'^<(div|ul|ol|table|figure|blockquote|h[1-6]|p|a name)', p) or p.startswith('<a name='):
            out.append(p)              # already block-level; leave alone
        else:
            out.append('<p>'+p+'</p>')
    return "\n".join(out)

# The site's real child-theme CSS (Katie's style.css), copied to _reference/. Rules 9e.
_css=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"_reference","cls-theme-style.css")
SITE_CSS=open(_css,encoding='utf-8').read() if os.path.exists(_css) else ""

s=open(sys.argv[1],encoding='utf-8').read()
html=[autop(m.group(1)) for m in
      re.finditer(r'\[vc_column_text[^\]]*\]\n\n(.*?)\n\n\[/vc_column_text\]', s, re.S)]
for q,a in re.findall(r'vc_tta_section title="([^"]+)"[^\]]*\]\[vc_column_text css=""\]\n\n(.*?)\n\n\[/vc_column_text\]', s, re.S):
    html.append(f'<details style="border-bottom:1px solid #e5e5e5;padding:10px 0;">'
                f'<summary style="font-weight:700;cursor:pointer;">{q}</summary>{autop(a)}</details>')
page=('<!doctype html><meta charset="utf-8"><title>Pantheon preview</title>'
 '<meta name="viewport" content="width=device-width, initial-scale=1">'
 '<style>body{font-family:-apple-system,Helvetica,Arial,sans-serif;color:#333;max-width:780px;'
 'margin:0 auto;padding:28px 16px;line-height:1.6;}h3{font-size:22px;margin:34px 0 10px;}'
 'a{color:#007A8A;}p{margin:0 0 16px;}'
 + SITE_CSS +
 '</style>'
 '<p style="background:#fffbe6;border:1px solid #f0e0a0;padding:10px 14px;font-size:13px;">'
 'LOCAL PREVIEW. Paragraph breaks simulate WordPress wpautop. Narrow the window to test phone stacking.</p>'
 + "\n".join(html))
open(sys.argv[2],"w",encoding='utf-8').write(page)
print("wrote",sys.argv[2])
