#!/usr/bin/env python3
"""
CLS markdown -> WPBakery shortcode converter.

Authoritative ruleset: _templates/wpbakery-rules.md. This script implements it;
where the two disagree, the rules doc wins and this script is the bug.

Usage:
    python3 tools/wpb_convert.py "working/blog-drafts/MMYY - CLS - Blog - Slug.md" \
                                 "working/wpbakery-output/MMYY - CLS - WPB - Slug.txt"

Recognised markdown constructs:
    ## N. Heading            numbered body section -> <a name><h3>, TOC entry
    ### What to check:       -> checklist box (absorbs the list that follows)
    **You're <X> when:** text   -> verdict bar (any "You're ... when" label)
    **Label:** + list        -> action plan box (consecutive pairs grouped)
    ### Other subhead        -> <strong> lead-in
    * / -  item              -> <ul>
    1. item                  -> <ol>
    > text                   -> <blockquote> in its own block
    <!-- CTA: slug -->       -> WPBakery section of _ctas/<slug>.md
    <!-- CARD: name -->      -> stat card: absorbs the **Title** line, the two-column
                                table, and the *Sources...* line that follow (rules 9d)

Output opens with the posting guide (rules section 11): one HTML comment built
from the draft's metadata table, ending in the cut line.
"""
import re, sys, time, random, os

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Lists, boxes, chips and verdicts are styled by the site's style.css (v1.7, live 2026-12-09).
# Emit classes only, never inline styles (wpbakery-rules.md 9e).
LI='<li>%s</li>'
CHIPS=["", " cls-chip--programs", " cls-chip--muted", " cls-chip--stop"]  # teal, cyan, grey, orange ("stop" last)

# Markdown backslash escapes (\$, \&, \*, \[ ...) are added by markdown formatters and must render
# as the bare character. Shield them from the bold/italic/link rules, then restore them unescaped.
# (2026-12-04: SBIR post shipped with \$700,000 on the page.)
_ESC=re.compile(r'\\([!-/:-@\[-`{-~])')
def unescape_md(t):
    return _ESC.sub(r'\1', t)

def inline(t):
    t=_ESC.sub(lambda m: chr(0xE000+ord(m.group(1))), t)
    t=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<a href="\2">\1</a>', t)
    # Bold wrapping an italic tail: **For *Product*** -> <strong>For <em>Product</em></strong>.
    # Must run before the plain bold rule. A non-greedy .+? here does NOT work: it stops
    # at the inner italic's closing asterisk and emits mis-nested <strong>..<em>..</strong></em>.
    t=re.sub(r'\*\*([^*\n]*)\*([^*\n]+)\*\*\*', r'<strong>\1<em>\2</em></strong>', t)
    t=re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', t)
    t=re.sub(r'(?<!\*)\*([^*\n]+)\*(?!\*)', r'<em>\1</em>', t)
    t=re.sub(r'[\uE000-\uE07F]', lambda m: chr(ord(m.group(0))-0xE000), t)
    return t

MEDIA_BASE="https://www.califesciences.org/wp-content/uploads"

def media_url(fname):
    """CLS WordPress media path: /wp-content/uploads/YYYY/MM/<file>.
    Year and month come from the MMYY prefix on the asset filename."""
    m=re.match(r'^(\d{2})(\d{2})[-_ ]', fname)
    if not m: raise ValueError("asset filename must start with MMYY: "+fname)
    mm,yy=m.group(1),m.group(2)
    return f"{MEDIA_BASE}/20{yy}/{mm}/{fname}"

def slug(h):
    h=re.sub(r'^\d+\.\s*','',h).lower().replace("'","").replace("’","")
    return re.sub(r'\s+','-',re.sub(r'[^a-z0-9\s-]','',h).strip())

def cta_wpb(sl):
    with open(os.path.join(ROOT,"_ctas",f"{sl}.md")) as f:
        return f.read().split("## WPBakery",1)[1].strip()

def lst(items, ordered=False):
    tag="ol" if ordered else "ul"
    return f'<{tag} class="cls-list">'+"".join(LI%i for i in items)+f'</{tag}>'

# Tables, stat cards, and CTA boxes are styled by the site's style.css (Katie, Nov 2026).
# Emit classes only: inline styles here would override her CSS and drift from it.
def table(head, rows):
    thead="<thead><tr>"+"".join(f"<th>{c}</th>" for c in head)+"</tr></thead>"
    tbody="<tbody>"+"".join("<tr>"+"".join(f"<td>{c}</td>" for c in r)+"</tr>" for r in rows)+"</tbody>"
    return '<div class="cls-table-wrap"><table class="cls-table">'+thead+tbody+'</table></div>'

def table_source(text):
    """Italic Source(s): line under a table. The class supplies the italics."""
    return f'<p class="cls-table-source">{text}</p>'

def box(title, items):
    return ('<div class="cls-box">'
      f'<p class="cls-box-title">{title}</p>'
      '<ul>'+"".join(LI%i for i in items)+'</ul></div>')

def card(title, rows, src):
    body="".join("<tr><td>"+re.sub(r'</?strong>','',l)+"</td><td>"+v+"</td></tr>" for l,v in rows)
    return ('<div class="cls-stat-card">'
      f'<p class="cls-stat-card-title">{title}</p>'
      '<table class="cls-stat-table"><tbody>'+body+'</tbody></table>'
      +(table_source(src) if src else '')
      +'</div>')

def verdict(label, text):
    return ('<div class="cls-verdict">'
      f'<p><span class="cls-verdict-label">{label}:</span> {text}</p></div>')

def plan(title, phases):
    rows=[]
    for n,(label,items) in enumerate(phases):
        rows.append(f'<p><span class="cls-chip{CHIPS[n%len(CHIPS)]}">{label}</span></p>')
        rows.append('<ul>'+"".join(LI%i for i in items)+'</ul>')
    return ('<div class="cls-box">'
      f'<p class="cls-box-title">{title}</p>'+"".join(rows)+'</div>')

def tab_id():
    return f"{int(time.time()*1000)+random.randint(1,9999)}-{'%08x'%random.getrandbits(32)}-{'%04x'%random.getrandbits(16)}"

def parse(md):
    """Split the markdown into title, key takeaways, intro, body sections and FAQ."""
    body=md[md.index("\n# ")+1:] if "\n# " in md else md
    title=re.search(r'^#\s+(.+)$', body, re.M).group(1).strip()
    lines=body.split("\n")
    kt=[]; intro=[]; sections=[]; faq=[]; faq_title=""
    mode=None; cur=None; fq=None
    for ln in lines:
        if ln.startswith("# "): continue
        if re.match(r'^##+\s+Key [Tt]akeaways', ln): mode="kt"; continue
        if ln.startswith("## FAQ"): mode="faq"; faq_title=ln.lstrip("#").strip(); cur=None; continue
        if ln.startswith("## "):
            mode="body"; cur={"h":ln[3:].strip(),"lines":[]}; sections.append(cur); continue
        if mode=="kt":
            m=re.match(r'^(\s*)[*-]\s+(.*)$', ln)
            if m:
                if len(m.group(1))>=2 and kt: kt[-1][1].append(m.group(2).strip())
                else: kt.append([m.group(2).strip(), []])
            elif ln.strip(): mode="intro"; intro.append(ln)
        elif mode=="faq":
            if ln.startswith("### "): fq={"q":ln[4:].strip(),"a":[]}; faq.append(fq)
            elif ln.strip() and fq: fq["a"].append(ln.strip())
        elif mode=="body" and cur is not None: cur["lines"].append(ln)
        elif intro or ln.strip(): intro.append(ln)   # keep blank lines once the intro has started, so paragraphs survive
    flat=[]
    for parent,kids in kt:
        if kids:
            joined=", ".join(kids[:-1])+", and "+kids[-1] if len(kids)>1 else kids[0]
            parent=parent.rstrip(":") + " " + joined + "."
        flat.append(inline(parent))
    return title, flat, intro, sections, faq, faq_title

def render(block_lines):
    out=[]; buf=[]; items=[]; ordered=False; skip=False; box_title=None; in_quote=False; cd=None
    def fp():
        if buf: out.append(("p", inline(" ".join(buf)))); buf.clear()
    def fl():
        nonlocal items, box_title
        if items:
            out.append(("box",(box_title,list(items))) if box_title else (("ol" if ordered else "ul"), list(items)))
            items=[]; box_title=None
    for ln in block_lines:
        t=ln.strip()
        if t.startswith("<!-- CARD:"):
            fp(); fl(); cd={"title":"","rows":[],"src":""}; continue
        if cd is not None:
            if not t: continue
            mt=re.match(r'^\*\*(.+)\*\*$', t)
            if mt and not cd["title"] and not cd["rows"]: cd["title"]=inline(mt.group(1)); continue
            if t.startswith("|"):
                cells=[c.strip() for c in t.strip().strip("|").split("|")]
                if not re.match(r'^[\s:|-]+$', t) and any(cells): cd["rows"].append((inline(cells[0]), inline(cells[1])))
                continue
            if cd["rows"] and re.match(r'^\*[^*].*\*$', t): cd["src"]=inline(t[1:-1]); t=""
            out.append(("card",(cd["title"],cd["rows"],cd["src"]))); cd=None
            if not t: continue
        if not t: fp(); fl(); skip=False; in_quote=False; continue
        if t.startswith("<!-- CTA:"):
            fp(); fl(); out.append(("cta", re.search(r'<!-- CTA:\s*([a-z-]+)', t).group(1))); skip=True; continue
        if skip or t=="---": continue
        if t.startswith(">"):
            fp(); fl()
            # A blockquote cannot contain a heading — strip any markers so they
            # never leak into the output as literal "##".
            txt=inline(re.sub(r'^#+\s*', '', t.lstrip(">").strip()))
            if in_quote and out and out[-1][0]=="quote":
                out[-1]=("quote", (out[-1][1]+" "+txt).strip())
            else:
                out.append(("quote", txt)); in_quote=True
            continue
        in_quote=False
        mi=re.match(r'^\\?\[IMAGE PLACEHOLDER:\s*(.+?)\s*\\?\]$', t)
        if mi:
            fp(); fl(); out.append(("image",{"file":mi.group(1),"caption":"","alt":""})); continue
        if t.startswith("CAPTION:") and out and out[-1][0]=="image":
            out[-1][1]["caption"]=inline(t[len("CAPTION:"):].strip()); continue
        if t.startswith("ALT:") and out and out[-1][0]=="image":
            out[-1][1]["alt"]=t[len("ALT:"):].strip(); continue
        if t.startswith("|"):
            fp(); fl()
            cells=[c.strip() for c in t.strip().strip("|").split("|")]
            if re.match(r'^[\s:|-]+$', t):      # separator row — discard
                continue
            if out and out[-1][0]=="table":     # append to the table in progress
                out[-1][1][1].append([inline(c) for c in cells])
            else:
                out.append(("table", ([inline(c) for c in cells], [])))
            continue
        if t.startswith("### "):
            fp(); fl(); label=t[4:].strip().rstrip(":")
            if label.lower()=="what to check": box_title=label
            else: out.append(("p","<strong>"+inline(label)+"</strong>"))
            continue
        m=re.match(r'^(\*|-|(\d+)\.)\s+(.*)$', t)
        if m:
            fp(); ordered=bool(m.group(2)); items.append(inline(m.group(3))); continue
        mv=re.match(r"^\*\*(You[’']re .{1,60}? when):\*\*\s*(.+)$", t)
        if mv: fp(); fl(); out.append(("verdict",(mv.group(1), inline(mv.group(2))))); continue
        mc=re.match(r'^\*\*(.+?):\*\*$', t)
        if mc: fp(); fl(); out.append(("chip", mc.group(1))); continue
        fl(); buf.append(t)
    fp(); fl()
    return out

def mark_sources(items):
    out=[]
    for k,v in items:
        m=re.fullmatch(r'<em>(Sources?:.*)</em>', v) if k=="p" else None
        if m and out and out[-1][0]=="table": out.append(("tsrc", m.group(1))); continue
        out.append((k,v))
    return out

def group_plan(items):
    out=[]; i=0
    while i<len(items):
        if items[i][0]=="chip" and i+1<len(items) and items[i+1][0]=="ul":
            phases=[]
            while i+1<len(items) and items[i][0]=="chip" and items[i+1][0]=="ul":
                phases.append((items[i][1], items[i+1][1])); i+=2
            out.append(("plan", phases)); continue
        out.append(items[i]); i+=1
    return out

def to_html(kind,val):
    return {"p":lambda v:v, "ul":lambda v:lst(v), "ol":lambda v:lst(v,True),
            "table":lambda v:table(v[0],v[1]), "tsrc":table_source, "card":lambda v:card(*v),
            "box":lambda v:box(v[0],v[1]), "verdict":lambda v:verdict(v[0],v[1]),
            "plan":lambda v:plan("Where to start",v), "chip":lambda v:f"<strong>{v}:</strong>"}[kind](val)

# ---------------------------------------------------------------- posting guide
# Lede standard: Lede/_shared/best-practices/posting-guide-block.md. CLS specifics:
# _templates/wpbakery-rules.md section 11. Every value the poster types into
# WordPress sits on its own line, with no label and no leading space, so a
# triple-click copies exactly the value. The block is one HTML comment and its last
# line is the cut line, so deleting "through the cut line" removes the whole comment.
CATEGORIES=["Advocacy","CLS","Events","Industry","Innovation","Member Voice"]
SITE="https://www.califesciences.org"
CUT="✂ ✂ ✂  CUT HERE: DELETE THIS LINE AND EVERYTHING ABOVE IT  ✂ ✂ ✂ -->"

def metadata(md):
    head=md[:md.index("\n# ")] if "\n# " in md else ""
    meta={}
    for ln in head.split("\n"):
        m=re.match(r'^\|\s*\**([^|*]+?)\**:?\s*\|\s*(.*?)\s*\|\s*$', ln)
        if m and not re.match(r'^[\s:-]+$', m.group(1)): meta[m.group(1).strip().rstrip(":").lower()]=unescape_md(m.group(2).strip())
    return meta

def safe(v):
    """Nothing inside the comment may close it early or be parsed as a shortcode."""
    return v.replace("--","–").replace("[","(").replace("]",")").replace("<","‹").replace(">","›")

TOPICS_FILE=os.path.join(ROOT,"_context","CLS-topics.md")
def topic_names():
    """Main topics and subtopics from _context/CLS-topics.md, as {name: parent or None}."""
    out={}; parent=None
    for ln in open(TOPICS_FILE).read().split("\n"):
        m=re.match(r'^\|\s*\*\*(.+?)\*\*\s*\|\s*\|', ln)
        if m: parent=m.group(1).strip(); out[parent]=None; continue
        m=re.match(r'^\|\s*\|\s*([^|]+?)\s*\|\s*`', ln)
        if m and parent: out[m.group(1).strip()]=parent
    return out

def topic_lines(raw, missing):
    """'Main > Sub; Main' -> checkbox lines. Unknown names are flagged so the poster isn't hunting for a box that doesn't exist."""
    if not raw:
        missing.append("Topics"); return ["MISSING: add a Topics row (1 to 3, from _context/CLS-topics.md)"]
    known=topic_names(); lines=[]
    for t in [x.strip() for x in raw.split(";") if x.strip()]:
        parts=[x.strip() for x in t.split(">")]
        name=parts[-1]; par=parts[0] if len(parts)>1 else None
        ok = name in known and (known[name]==par)
        if not ok:
            missing.append("Topics"); lines.append("MISSING: not a CLS topic: "+t); continue
        lines.append("☐ "+(par+" › "+name if par else name)+("" if par else "  (main topic)"))
    return lines

def posting_block(md, title, src, images):
    meta=metadata(md); missing=[]
    def need(key, label):
        v=meta.get(key,"").strip()
        if not v: missing.append(label); return "MISSING: add a "+label+" row to the draft's metadata table"
        return v
    is_b=" - Insights - " in os.path.basename(src)
    canon=need("canonical url","Canonical URL")
    if canon.startswith("/"): canon=SITE+canon
    slug_=canon.rstrip("/").rsplit("/",1)[-1] if canon.startswith("http") else canon
    cat=meta.get("category","").strip() or ("Member Voice" if is_b else "")
    if cat not in CATEGORIES:
        missing.append("Category"); cat="MISSING: add a Category row (one of: "+", ".join(CATEGORIES)+")"
    tags=need("tags","Tags"); desc=need("meta description","Meta description")
    feat=meta.get("featured image","").strip("` ")
    mmyy=os.path.basename(src)[:4]
    month=time.strftime("%B %Y", time.strptime(mmyy,"%m%y")) if re.fullmatch(r"\d{4}",mmyy) else "the publish month"
    files=([feat] if feat else [])+images
    if not feat: missing.append("Featured image")
    L=["<!--",
       "POSTING GUIDE: "+os.path.basename(src)[:-3],
       "Work top to bottom without leaving WordPress. Copy the line under each label.",
       "", "",
       "STEP 1. Add New Post, then Title",
       re.sub(r'[*_`]','',title),
       "", "STEP 2. Permalink slug",
       slug_,
       "", "STEP 3. Body",
       "Delete everything from the top of this file through the cut line, then paste the rest into the WPBakery Classic editor, Text tab.",
       "", "STEP 4. Yoast, Focus keyphrase",
       need("focus keyphrase","Focus keyphrase"),
       "", "STEP 5. Yoast, SEO title",
       need("meta title","Meta title"),
       "", "STEP 6. Yoast, Meta description",
       desc,
       "", "STEP 7. Yoast, Advanced, Canonical URL",
       "Leave this field EMPTY. Yoast sets the canonical to the post's own URL; a typed one can get the post dropped from Google.",
       "", "STEP 8. Excerpt (same text as the meta description)",
       desc,
       "", "STEP 9. Category",
       cat,
       "", "STEP 10. Tags",
       tags,
       "", "STEP 11. Topics (tick these in the Topics box; tick the subtopic only, not its main topic)"]
    L+=topic_lines(meta.get("topics","").strip(), missing)
    L+=["", "STEP 12. Featured image",
       feat or "MISSING: add a Featured image row to the draft's metadata table",
       "", "STEP 13. Confirm images are in the Media Library, uploaded in "+month+" (each one needs alt text)"]
    L+=["☐ "+f for f in files] or ["☐ (no images)"]
    L+=["", "STEP 14. Publish date",
        meta.get("publish date","").strip() or "Set per the content calendar",
        "", "STEP 15. Pre-flight, then Schedule",
        "☐ Preview: Key Takeaways and TOC render, TOC links jump, FAQ accordions open",
        "☐ No stray shortcode text, double asterisks, or raw markdown links on the page",
        "☐ Every image loads",
        "☐ One in-body link and every CTA link clicked",
        "☐ Yoast shows no red on SEO title or meta description",
        "☐ Social preview shows the featured image",
        "☐ After scheduling: tell Claude it's scheduled",
        "", "", CUT]
    return "\n".join(safe(l) if l not in ("<!--",CUT) else l for l in L)+"\n\n", missing

def convert(src,dst):
    md=open(src).read()
    title,kt,intro,sections,faq,faq_title=parse(md)
    P=['[vc_row][vc_column][vc_separator css=".vc_custom_1773174855904{margin-top: 35px !important;}"]']
    if len(sections)>=3:
        toc="\n".join(f' \t<li><a href="#{slug(s["h"])}">{re.sub(chr(94)+r"\d+\.\s*","",s["h"])}</a></li>' for s in sections)
        kti="\n".join(f' \t<li>{i}</li>' for i in kt)
        P.append('[vc_row_inner][vc_column_inner width="1/3"][vc_column_text css=".vc_custom_1774892922005{background-color: #F0F0F0 !important;border-color: #76BC2100 !important;}"]\n'
          '<div class="cls-toc">\n<div class="cls-toc-header"><span class="cls-toc-header-text">Table of Contents</span></div>\n<ul>\n'+toc+
          '\n</ul>\n</div>\n[/vc_column_text][/vc_column_inner][vc_column_inner width="2/3"][vc_column_text]\n'
          '<div class="cls-takeaways">\n<div class="cls-takeaways-header"><span class="cls-takeaways-header-text">Key Takeaways</span></div>\n<ul>\n'+kti+
          '\n</ul>\n</div>\n[/vc_column_text][/vc_column_inner][/vc_row_inner]')
    # The intro goes through the same block logic as a section (no heading), so an
    # image or CTA placed before section 1 breaks out instead of being dropped.
    for s in [{"h":None,"lines":intro}]+sections:
        chunk=[f'<a name="{slug(s["h"])}"></a><h3>{s["h"]}</h3>'] if s["h"] else []; blocks=[]
        for k,v in group_plan(mark_sources(render(s["lines"]))):
            if k in ("cta","quote","image"): blocks.append(("text",chunk)); chunk=[]; blocks.append((k,v))
            else: chunk.append(to_html(k,v))
        blocks.append(("text",chunk))
        for k,v in blocks:
            if k=="text":
                if v: P.append('[vc_column_text css=""]\n\n'+"\n\n".join(v)+'\n\n[/vc_column_text]')
            elif k=="quote": P.append('[vc_column_text css=""]\n\n<blockquote>\n<p>'+v+'</p>\n</blockquote>\n\n[/vc_column_text]')
            elif k=="image":
                # Rules section 6: images break out into their own inner row with a
                # separator. Matches 0526 Lab-Cost-Centers, 0726 Ecosystem, 0826 AlphaFold.
                P.append('[vc_row_inner][vc_column_inner][vc_separator css=""]'
                         f'[vc_single_image source="external_link" css="" custom_src="{media_url(v["file"])}"]'
                         '[/vc_column_inner][/vc_row_inner]')
                if v["caption"]:
                    P.append('[vc_column_text css=""]\n\n<em>'+v["caption"]+'</em>\n\n[/vc_column_text]')
            else: P.append(cta_wpb(v))
    P.append('[vc_separator css=""]')
    if faq:
        f=[f'[vc_tta_accordion title_tag="h3" section_title_tag="h6" color="white" c_icon="chevron" active_section="0" no_fill="true" collapsible_all="true" title="{faq_title}"]']
        for q in faq:
            f.append(f'[vc_tta_section title="{q["q"]}" tab_id="{tab_id()}"][vc_column_text css=""]\n\n'
                     +"\n\n".join(inline(a) for a in q["a"])+'\n\n[/vc_column_text][/vc_tta_section]')
        f.append('[/vc_tta_accordion]'); P.append("".join(f))
    P.append('[/vc_column][/vc_row]')
    want=re.findall(r'^\\?\[IMAGE PLACEHOLDER:\s*(.+?)\s*\\?\]$', md, flags=re.M)
    block,missing=posting_block(md, title, src, want)
    for m in missing: print("WARNING: posting guide is missing "+m)
    out=block+"".join(P)
    lost=[f for f in want if media_url(f) not in out]
    if lost: raise SystemExit(f"image placeholders missing from output: {lost}")
    open(dst,"w").write(out)
    return out, sections

if __name__=="__main__":
    out,sections=convert(sys.argv[1], sys.argv[2])
    print(f"wrote {sys.argv[2]} ({len(out)} chars, {len(sections)} sections)")
