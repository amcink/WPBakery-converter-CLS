# WPBakery Conversion Rules

This document defines the complete ruleset for converting markdown blog posts into WPBakery Page Builder shortcode. It is intended for use by a Claude Code agent executing the `wpbakery-converter` skill. Follow every rule exactly — do not improvise shortcode syntax, CSS class strings, or HTML structure.

---

## Step 0 — Identify Content Type

Before converting anything, classify the post as **Type A** or **Type B**. The type controls which blocks are included and in what order.

**Type A: CLS Blog Post**
- Longer, researched article
- H2 sections are numbered (e.g. "1. Facility and occupancy costs")
- Has a `## Key Takeaways` section
- Has a meaningful TOC (3+ H2/H3 headings in body copy)
- Has a FAQ accordion at the end
- No byline, no CTA block

**Type B: Insights Piece**
- Shorter opinion or thought-leadership article
- Has a byline (e.g. "Submitted by Name, Title")
- May have few or no H2 sections
- Has a CTA block before the FAQ
- Key Takeaways may appear as `### Key takeaways` (H3) — treat identically to H2
- TOC only included if 3+ H2/H3 headings appear in the body copy

**If unsure:** count the body headings (excluding Key Takeaways and FAQ) to decide on TOC inclusion.

**Before proceeding:** Ask the user: _"Is this a repurposed piece from Life Sciences Insights Magazine, or a new CLS blog post?"_ If it's a repurposed Insights piece and the issue URL or publication month/year is missing from the markdown, **stop and ask** before continuing.

---

## Pre-Processing

### Strip editorial metadata

The markdown may contain a metadata table at the very top with fields like publish date, keyphrase, canonical URL, meta title, and meta description. **Strip this entirely** — do not include it in the output.

### Identify SVG blocks

Before assembling output, scan the document for any `<svg>` blocks. For each one, invoke the **svg-exporter skill** to write a `.svg` file. The exporter returns a placeholder string to use in the shortcode output. Do not embed raw SVG code inline.

Placeholder format returned by svg-exporter:
```
[SVG-FILE: filename.svg — upload to WordPress media library and replace this placeholder with: [vc_single_image source="external_link" css="" custom_src="MEDIA_URL"]]
```

- Drop `<figure>` wrappers — pass only the SVG code to the exporter
- If a `<figcaption>` is present, render it as a `<p>` tag in the `vc_column_text` block immediately after the placeholder
- If no SVGs are present, skip this step entirely — do not mention it

---

## Canonical Shortcode Patterns

These patterns must be reproduced **character-for-character**, including CSS class strings and numeric timestamp values. Do not guess, abbreviate, or alter any attribute values.

### 1. Outer Wrapper (every post)

```
[vc_row][vc_column]
...all content here...
[/vc_column][/vc_row]
```

### 2. Opening Separator

Always the very first element inside the outer wrapper:

```
[vc_separator css=".vc_custom_1773174855904{margin-top: 35px !important;}"]
```

### 3. TOC + Key Takeaways Block

**Include only if the body copy has 3 or more H2/H3 headings** (excluding Key Takeaways and FAQ). If fewer than 3, skip this entire block.

This is a two-column `vc_row_inner` — left column (1/3) = Table of Contents, right column (2/3) = Key Takeaways. Each column contains a single `vc_column_text` block with a custom div wrapper.

```
[vc_row_inner][vc_column_inner width="1/3"][vc_column_text css=".vc_custom_1774892922005{background-color: #F0F0F0 !important;border-color: #76BC2100 !important;}"]
<div class="cls-toc">
<div class="cls-toc-header"><span class="cls-toc-header-text">Table of Contents</span></div>
<ul>
 	<li><a href="#section-1-slug">Section 1 Name</a></li>
 	<li><a href="#section-2-slug">Section 2 Name</a></li>
 	<li><a href="#section-3-slug">Section 3 Name</a></li>
</ul>
</div>
[/vc_column_text][/vc_column_inner][vc_column_inner width="2/3"][vc_column_text]
<div class="cls-takeaways">
<div class="cls-takeaways-header"><span class="cls-takeaways-header-text">Key Takeaways</span></div>
<ul>
 	<li>Takeaway one.</li>
 	<li>Takeaway two.</li>
 	<li>Takeaway three.</li>
</ul>
</div>
[/vc_column_text][/vc_column_inner][/vc_row_inner]
```

There is no separator row after the TOC/Takeaways block — body content continues directly into the next `[vc_row_inner]`.

**TOC content rules:**
- "Table of Contents" label is a `<span class="cls-toc-header-text">` inside `<div class="cls-toc-header">` — not an `<h3>` tag
- TOC entries are `<li><a href="#anchor-slug">Section name</a></li>` items inside the `<ul>` in the `cls-toc` div
- Anchor slugs: lowercase, spaces → hyphens (e.g. "Why terminology matters" → `#why-terminology-matters`)
- Numbered H2 sections: strip the number, link just the name (e.g. "1. Facility costs" → link text is "Facility costs")
- List all body headings in document order — no grouping or blank lines between entries
- Do **not** include the FAQ heading in the TOC
- For glossary posts, letter headings use the letter as anchor: `<li><a href="#a">A</a></li>`

**Key Takeaways rules:**
- "Key Takeaways" label is a `<span class="cls-takeaways-header-text">` inside `<div class="cls-takeaways-header">` — not an `<h3>` tag
- Takeaway items are `<li>` elements inside the `<ul>` in the `cls-takeaways` div — never plain text lines
- Source may be `## Key Takeaways` or `### Key takeaways` — treat identically

### 4. Byline Block (Type B only)

Appears immediately after the opening separator (or after the TOC block if one is present):

```
[vc_column_text css=""]

<em>Submitted by AUTHOR_NAME, TITLE.<br>
Originally published in <a href="ISSUE_URL">Life Sciences Insights Magazine, MONTH YEAR</a><br>
</em>

[/vc_column_text]
```

### 5. Body Text Blocks

Each distinct section of body content gets its own `vc_column_text` block.

```
[vc_column_text css=""]

CONTENT

[/vc_column_text]
```

**Section boundary rules:**
- One block per major section: intro, each H2 section, each standalone named section
- Do **not** wrap individual paragraphs in separate blocks — all paragraphs in a section share one block
- Preserve paragraph breaks as blank lines within the block

**Heading treatment inside blocks:**
- H2 section titles that appear in the TOC: render as `<a name="slug"></a><h3>Section Name</h3>`
- Named subheadings (non-numbered) that appear in the TOC: same treatment — `<a name="slug"></a><h3>Subheading</h3>`
- Glossary letter headings: `<a name="a"></a><h3>A</h3>`
- H2/H3/H4 headings that do **not** appear in the TOC: render as plain text, not heading tags
- Anchor slugs must exactly match the `href` values used in the TOC links

**Inline formatting rules — all formatting must be HTML, never markdown:**
- `**bold**` → `<strong>bold</strong>` — never output raw `**`
- `*italic*` → `<em>italic</em>` — never output raw `*`
- `[link text](url)` → `<a href="url">link text</a>` — never output raw markdown link syntax
- Bold text at the start of a paragraph (used as a pseudo-heading in Insights pieces) → `<strong>` HTML

**List rules:**
- Lists render as real HTML lists. Use `<ul>` for unordered, `<ol>` where the order carries meaning (e.g. the FAIR principles, whose sequence spells the acronym).
- Never output markdown bullet characters (-, *, •) or bare numbered lines.
- Standard list markup:

```
<ul class="cls-list"><li>Item text</li></ul>
```

- Key Takeaways are the exception to the styling, not the markup: they use the plain `<ul><li>` inside the `cls-takeaways` div (see section 3).

**Superseded rule (2026-09-03):** this document previously required lists to be flattened to plain text, one item per line. That produced walls of undifferentiated prose and was rejected. Real lists render correctly in `vc_column_text`, as the Key Takeaways block has always demonstrated.

### 6. Images (External URL)

Images break out of the surrounding `vc_column_text` block into their own inner row with a separator above:

```
[/vc_column_text][vc_row_inner][vc_column_inner][vc_separator css=""][vc_single_image source="external_link" css="" custom_src="IMAGE_URL"][/vc_column_inner][/vc_row_inner][vc_column_text css=""]
```

This exact string is used by the 0526 Lab Cost Centers, 0726 Ecosystem Advantage, and 0826 AlphaFold posts. Do not simplify it — a bare `[vc_single_image]` between two text blocks does not render the same way.

**Source markup in the draft.** Charts and images are flagged in markdown as a three-line block:

```
\[IMAGE PLACEHOLDER: 0926-CLS-Slug-chart-name.png\]
CAPTION: One sentence stating the takeaway, not the chart title.
ALT: Full accessible description including the key figures.
```

**Media URL.** Do not leave a placeholder in the output. CLS WordPress media URLs are predictable:

```
https://www.califesciences.org/wp-content/uploads/YYYY/MM/<filename>
```

`tools/wpb_convert.py` derives `YYYY/MM` from the `MMYY` prefix on the asset filename (`0926-…` → `2026/09`), so **every chart and banner file must carry the post's MMYY prefix**. The folder is WordPress's *upload* month, not the publish month — if images are uploaded in a different month than the URLs assume, every image link breaks. Flag this in the post's alt-text doc.

**Caption.** Render as bare `<em>` (no `<p>` wrapper) in its own text block immediately after the image row:

```
[vc_column_text css=""]

<em>CAPTION TEXT</em>

[/vc_column_text]
```

**Alt text.** Discard it from the shortcode — WPBakery's external-link image does not carry an alt attribute. Alt text goes in the WordPress media library instead (in the Lede workflow it is delivered in a separate alt-text doc per post). Every image needs alt text, including the banner.

### 7. SVG / Figure Blocks

See **Pre-Processing** above. Always use the svg-exporter placeholder — never embed raw SVG inline.

### 8. Blockquotes

The CLS theme renders a blockquote as a grey callout box with a teal quote icon. It is the house pull-quote element — do not build a custom box for this.

```
[vc_column_text css=""]

<blockquote>
<p>BLOCKQUOTE_TEXT</p>
</blockquote>

[/vc_column_text]
```

- **A run of consecutive `>` lines is ONE blockquote, not one per line.** Merge them into a single `<p>`. Emitting a block per line produces a stack of separate grey boxes on the page. This shipped as a bug on 2026-09-04.
- **Never put a markdown heading inside a blockquote.** `> ## $188,883` renders the `##` as literal text. Strip heading markers; use `<strong>` for emphasis instead.
- House pattern is one paragraph with a bold lead-in, as used in both glossary posts:
  `<p><strong>Our observation:</strong> …</p>`
- To make a figure stand out, lead the sentence with it inside the `<strong>`: `<p><strong>$188,883 is the average annual wage…,</strong> roughly double…</p>`
- Do not merge blockquotes with adjacent paragraphs
- Bold text inside a blockquote → `<strong>` inside the `<p>` tag
- Strip the markdown `>` prefix

### 9. Alphabet / Jump Navigation (Glossary posts)

Render as a single line of linked letters in its own `vc_column_text` block:

```
[vc_column_text css=""]

<a href="#a">A</a> · <a href="#b">B</a> · <a href="#c">C</a> · ...

[/vc_column_text]
```

Anchor targets on letter headings in the body must exactly match these `href` values.

### 9a. Recurring Callout Blocks

Some Type A posts repeat a named element in every section (a checklist, a "you are ready when" verdict). Render these as styled boxes rather than plain prose, so a long text-only post has visual rhythm. Both patterns reuse the CTA block's structure, which is proven to survive WPBakery.

**Checklist box**: use when an H3 subhead introduces a list of check questions. The subhead is absorbed into the box header and is not rendered separately.

```
<div class="cls-box"><p class="cls-box-title">HEADER TEXT</p><ul><li>ITEM</li></ul></div>
```

**Verdict bar**: use for a short recurring conclusion line. The green bar signals a positive state.

```
<div class="cls-verdict"><p><span class="cls-verdict-label">LABEL:</span> TEXT</p></div>
```

Use these only for genuinely recurring elements. A one-off box reads as an error rather than a pattern.

**Action plan box**: use when a section presents phased or triaged actions (do now / do later / do not do). Each phase gets a chip and its own list. Chips in order: `cls-chip` (teal), `cls-chip cls-chip--programs` (cyan), `cls-chip cls-chip--muted` (grey), `cls-chip cls-chip--stop` (orange, reserved for the "stop" phase, so it comes last). Write the label as normal text; the stylesheet sets the capitals.

```
<div class="cls-box"><p class="cls-box-title">BOX TITLE</p><p><span class="cls-chip">PHASE LABEL</span></p><ul><li>ITEM</li></ul></div>
```

**Body lists** are `<ul class="cls-list">` / `<ol class="cls-list">` with plain `<li>`.

All four are styled by the site's style.css (section 9e). No inline styles.

**Coverage check.** Before delivering a Type A conversion, list every numbered section and confirm each one carries at least one visual element (list, callout, quote, image). A section of unbroken prose in an otherwise structured post reads as an oversight, and the closing section is the one most often missed.

---

### 9d. Stat Cards (added 2026-11-09)

Use a stat card for a recurring "at a glance" snapshot that repeats across sections, such as one per region in the 1126 Regions post. In the markdown it is a comment tag followed by a bold title, a two-column table, and an italic sources line:

```
<!-- CARD: region-snapshot -->

**Bay Area at a Glance**

|  |  |
| :---- | :---- |
| **Direct jobs** | 107,409 |

*Sources: ...*
```

The card is styled by the site's `style.css` (teal top bar, muted labels on the left, bold values on the right, sources line inside the card). Emit classes only, no inline styles:

```
<div class="cls-stat-card"><p class="cls-stat-card-title">TITLE</p><table class="cls-stat-table"><tbody><tr><td>LABEL</td><td>VALUE</td></tr></tbody></table><p class="cls-table-source">SOURCES</p></div>
```

`tools/wpb_convert.py` builds it in `card()`. The empty header row and the separator row are discarded, and so is the bold on the labels.

### 9e. Site CSS Classes (added 2026-11-19, updated 2026-12-09)

In Nov 2026 Katie added CLS post styles to the theme's `style.css` and re-marked the live Regions post to use them. **Tables, stat cards, table source lines, and CTA boxes carry classes and no inline styles.** Inline styles override the stylesheet, so a post built the old way ignores any later design change and has to be fixed by hand in WordPress. (Reference in the Lede workspace: the Regions post as Katie re-marked it, Nov 2026.)

Classes on the live site (read from califesciences.org, 2026-11-19):

| Element | Classes |
| --- | --- |
| Data table | `cls-table-wrap` (div) > `cls-table` (table); plain `<th>`/`<td>` |
| Source line under a table or card | `<p class="cls-table-source">` (CSS adds the italics, so no `<em>`) |
| Stat card | `cls-stat-card` > `cls-stat-card-title`, `cls-stat-table` |
| CTA box | `cls-cta-box` > `cls-cta-box-title`, plain `<p>` body, `cls-cta-box-button` link |
| CTA color modifiers | default = teal `#007A8A`; `cls-cta-box--programs` = cyan `#00ACD8`; `cls-cta-box--dark` = `#003d45`; `cls-cta-box--events` = purple; `cls-cta-box--savings` = green (CLSAdvantage); `cls-cta-box--member-voice` = orange |
| Body list | `cls-list` on `<ul>`/`<ol>`, plain `<li>` |
| Checklist / action plan box | `cls-box` > `cls-box-title`, plain `<ul>`; chips `cls-chip` (+ `--programs`, `--muted`, `--stop`) |
| Verdict bar | `cls-verdict` > `<p>` > `cls-verdict-label` |
| TOC / Key Takeaways | `cls-toc*`, `cls-takeaways*` (unchanged, section 3) |
| Timeline (not yet used by the converter) | `cls-timeline` > `cls-milestone` > `cls-milestone-meta`, `-year`, `-place`, `-title`, `-why`, `-why-label` |

**Every CTA uses a class.** Each `_ctas/` block carries its modifier class (Events, CLSAdvantage, Member Voice added in style.css v1.7); none sets colours inline. Subscribe to Mike uses `cls-cta-box--dark`.

**Katie's stylesheet is the authority.** Where style.css defines a style for an element, adopt it as-is, even if it differs from a color or size we used before. Don't ask Katie to confirm her own choices; only ask about elements her CSS doesn't cover yet.

**style.css v1.7 (live 2026-12-09)** added the CTA modifiers, `cls-list`, `cls-box`, `cls-chip` and `cls-verdict` (Lede wrote them, AMC uploaded them). The theme header `Version:` was bumped 1.6 to 1.7 because the stylesheet is served at `?ver=<Version>` with a one-year browser cache: **any future style.css change must bump the version too**, or returning visitors keep the old file. Reference copy: `_reference/cls-theme-style.css`. `tools/wpb_check.py` fails any inline `style=` on lists, boxes, chips, verdicts or CTAs.

**WordPress round-trip artifacts.** A post copied back out of WordPress shows `&amp;` for `&`, `&nbsp;` blank lines, and line breaks between tags. These come from the editor and are not edits. Ignore them when comparing.

### 9c. Data Tables

Markdown pipe tables render as a full HTML table inside the surrounding `vc_column_text` block. The wrapper div is required — without it a wide table breaks the page layout on mobile instead of scrolling.

```
<div class="cls-table-wrap"><table class="cls-table"><thead><tr><th>HEADER</th></tr></thead><tbody><tr><td>CELL</td></tr></tbody></table></div>
<p class="cls-table-source">Source: ...</p>
```

- Styling comes from the site's `style.css` (section 9e): teal header row with white bold text, body rows separated by a light rule. No inline styles.
- An italic `*Source: ...*` or `*Sources: ...*` line directly after a table becomes `<p class="cls-table-source">` with the `<em>` dropped
- Discard the markdown separator row (`|---|---|`) — it is alignment syntax, not data
- Inline formatting inside cells (bold, links) is converted normally
- A table counts as a visual element for the coverage check below
- **Never let a table fall through to paragraph handling.** Before this pattern existed, pipe rows collapsed into a single run-on paragraph of `|` characters and both wage tables in the 0926 post were destroyed silently. `tools/wpb_check.py` now fails on raw markdown, but check the rendered table anyway.

### 10. CTA Block (Type B only)

Appears just before the closing separator and FAQ accordion. Always use this exact wording and these exact URLs regardless of how the CTA appears in the source markdown:

```
[vc_column_text css=""]

<em>Get the latest thought leadership from California's life sciences sector in the quarterly <a href="https://www.califesciences.org/life-sciences-insights/">Life Sciences Insights magazine</a>. Share your own news and insights with <a href="https://www.califesciences.org/member-voice/">CLS Member Voice</a>.</em>

[/vc_column_text]
```

### 11. Closing Separator (before FAQ)

```
[vc_separator css=""]
```

### 12. FAQ Accordion

```
[vc_tta_accordion title_tag="h3" section_title_tag="h6" color="white" c_icon="chevron" active_section="0" no_fill="true" collapsible_all="true" title="FAQ: SECTION_TITLE"][vc_tta_section title="QUESTION_1" tab_id="TAB_ID_1"][vc_column_text css=""]

ANSWER_1

[/vc_column_text][/vc_tta_section][vc_tta_section title="QUESTION_2" tab_id="TAB_ID_2"][vc_column_text css=""]

ANSWER_2

[/vc_column_text][/vc_tta_section][/vc_tta_accordion]
```

- `title=""` on `vc_tta_accordion` = the FAQ heading as written in the markdown
- Question text in `title=""` attributes: reproduce exactly, preserving capitalisation
- Answer text: plain paragraphs only — no markdown formatting, no bullet characters
- Tab IDs format: `TIMESTAMP-XXXXXXXX-XXXX` where TIMESTAMP is a 13-digit Unix ms timestamp and the remainder are hex segments — generate a distinct value for every section

---

## Assembly Order

### Type A (CLS Blog Post)

```
[vc_row][vc_column]
[opening separator]
[TOC/Takeaways block + inner separator row]   ← only if 3+ headings
[body section blocks, one per H2/section]
[closing separator]
[FAQ accordion]
[/vc_column][/vc_row]
```

### Type B (Insights Piece)

```
[vc_row][vc_column]
[opening separator]
[TOC/Takeaways block + inner separator row]   ← only if 3+ headings
[byline block]
[body section blocks, one per section]
[CTA block]
[closing separator]
[FAQ accordion]
[/vc_column][/vc_row]
```

**Output format:** Deliver the complete shortcode as a single unbroken block of text. Do not add line breaks between shortcode tags that are meant to be inline (e.g. the image row pattern closes and reopens text blocks on the same line).

---

## Common Mistakes — Never Do These

| Mistake | Rule |
|---|---|
| Inline `style=""` on tables, stat cards, source lines, CTA boxes, lists, checklist/action-plan boxes, chips, or verdict bars | Use the `cls-` classes in section 9e; the theme's style.css styles them |
| Embedding raw SVG code inline | Always use svg-exporter and placeholder |
| Outputting `**bold**` or `*italic*` as-is | Convert to `<strong>` / `<em>` HTML |
| Outputting `[text](url)` as-is | Convert to `<a href="url">text</a>` |
| Using bullet characters (-, *, •) in lists | Convert to real `<ul>`/`<ol>` with `<li>` items |
| Flattening a list into plain text lines | Lists must be real HTML lists — see List rules |
| Using plain text for Key Takeaways | Must always be `<ul><li>...</li></ul>` |
| Wrapping each paragraph in its own `vc_column_text` | One block per section, not per paragraph |
| Modifying CSS class strings | Reproduce exactly, including numeric timestamp portions |
| Including the editorial metadata table in output | Strip it entirely before conversion |
| Emitting one blockquote block per `>` line | A run of `>` lines is ONE blockquote — merge into a single `<p>` |
| Leaving a markdown heading inside a blockquote | Strip `#` markers; the `##` renders as literal text |
| Letting a markdown pipe table fall through to paragraph handling | Render as an HTML table per section 9c — otherwise rows collapse into a run of `\|` characters |
| Leaving `[IMAGE PLACEHOLDER]` in delivered output | Emit the real media URL per section 6 |
| A bare `[vc_single_image]` between two text blocks | Images need the full inner-row + separator wrapper |
| Adding extra `[vc_row]` wrappers around sections | Entire post is one `[vc_row][vc_column]` |
| Including the FAQ heading in the TOC | TOC covers body headings only |
| Using `<h2>` tags in body text | Use `<h3>` for TOC-linked headings |
| Using `<h3>` for TOC/Takeaways labels | Use `<span class="cls-toc-header-text">` / `<span class="cls-takeaways-header-text">` inside their header divs |
| Bare `<a>` links in the TOC | TOC entries must be `<li><a href="...">...</a></li>` inside the `cls-toc` `<ul>` |

---

## Known Edge Cases

- **SVGs absent from a post:** skip the svg-exporter entirely — do not note or flag their absence
- **SVG Visual mode stripping:** SVGs must be exported as files and uploaded to WordPress media library. Inline SVG in WPBakery is destroyed if the Visual editor tab is ever toggled. Always use the placeholder/file approach.
- **Key Takeaways must be bulleted:** use `<ul><li>` HTML inside the `cls-takeaways` div — plain text lines will not render as bullets in WordPress
- **Named subheadings need H3 + anchors:** any heading that appears in the TOC must get `<a name="slug"></a><h3>` treatment so TOC links resolve
- **CTA block wording is canonical:** always use the exact wording and URLs defined in section 10, regardless of how the source markdown words it
- **Bold as pseudo-headings:** in Insights pieces, bold text at the start of a paragraph functions as a lead-in — convert to `<strong>`, never leave as raw `**`
- **All formatting is HTML:** WPBakery's code editor renders HTML, not markdown — always convert before output
- **Insights piece attribution:** if the issue URL or publication date is missing from the markdown, stop and ask the user before continuing

---

## 11. Posting Guide (added 2026-11-10)

CLS implementation of Lede's posting-guide standard (kept in the Lede workspace, not needed to run the converter). This section records the CLS specifics.

- **Generated by** `tools/wpb_convert.py` (Type A and B) and `tools/wpb_typec.py` (Type C) from the draft's metadata table. It replaces the old `TITLE:` first line. Never hand-edit the guide: fix the draft and re-run.
- **Checked by** `tools/wpb_check.py`. It fails if the guide is missing, incomplete (`MISSING`), indented, or contains `--`, `<`, `[` or `]`.
- **Paste target:** WPBakery Classic editor, Text tab.
- **Category** must be exactly one of: Advocacy, CLS, Events, Industry, Innovation, Member Voice. Claude picks the most relevant when drafting. Type B (Insights) defaults to Member Voice.
- **Tags:** one comma-separated line from `_context/CLS-tags.md`, with `&` written as `&amp;`.
- **Topics** (added 2026-12-08): 1–3 from `_context/CLS-topics.md`, written in the metadata table as `Main topic > Subtopic; …`. The guide prints them as checkboxes to tick in WordPress's Topics box (subtopic only, not its main topic). The converter checks every name against the reference file and prints MISSING for an unknown one, so wpb_check fails.
- **Canonical URL:** used only to derive the slug (its last segment; a relative path is expanded to `https://www.califesciences.org/…`). The guide's Yoast canonical step says **leave the field EMPTY**, so Yoast self-canonicalizes. A typed canonical without a trailing slash has de-indexed a post before. Lede standard: `posting-guide-block.md`.
- **Media check:** lists the featured image plus every `[IMAGE PLACEHOLDER]`, and names the upload month from the file's MMYY prefix, because CLS media URLs include `/YYYY/MM/`.
- **Excerpt:** same text as the meta description.
- **Pre-flight lines** mirror `_templates/preflight-checklist.md`.
