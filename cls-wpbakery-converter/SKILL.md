---
name: cls-wpbakery-converter
description: Converts a finished California Life Sciences (CLS) blog post written in markdown into WPBakery shortcode for califesciences.org, opening with a step-by-step WordPress posting guide. Use when someone asks to convert a post to WPBakery, make it WordPress-ready, or get the code to paste into the CLS site. Handles CLS blog posts (Type A) and Insights / Member Voice pieces (Type B).
---

# CLS WPBakery converter

Turns a finished CLS post in markdown into shortcode that pastes straight into the WPBakery editor on califesciences.org. All styling comes from the site's style.css, so the output carries CSS classes and no inline styles.

**Run the scripts. Never convert by hand.** Two scripts in this skill's `tools/` folder do the work. Hand-built output has shipped raw markdown and duplicated CTAs before. `_templates/wpbakery-rules.md` is the full ruleset; where a script and the rules disagree, the rules win. Report the disagreement to the user rather than hand-patching around it.

Paths below are relative to this skill's folder.

## Steps

1. **Get the post as a markdown file.** If the user pasted text or uploaded a .docx, save it as markdown first. Name it `MMYY - CLS - Blog - Title-Slug.md` (or `MMYY - CLS - Insights - Title-Slug.md` for an Insights / Member Voice piece), where MMYY is the publish month. The name matters: `Insights` marks a Type B piece, and MMYY sets the image upload folder.
2. **Convert:**
   `python3 tools/wpb_convert.py "<post>.md" "<MMYY - CLS - WPB - Title-Slug>.txt"`
3. **Check:**
   `python3 tools/wpb_check.py "<output>.txt"`
4. **Read the check results** (below), fix what's needed in the **markdown**, then convert and check again.
5. **Deliver the .txt file** as a download, not pasted into the chat. Tell the user to follow the posting guide at the top of the file.

## Reading the check results

**Must be fixed before delivery.** Fix these in the markdown, never in the output:
- raw markdown in the output (`**bold**`, `[link](url)`, `\$`)
- inline styles, unbalanced tags, a CTA that isn't a `cls-cta-box`

**Report to the user and let them decide.** These are not errors in the conversion:
- *posting guide complete*: the draft's metadata table is missing rows (Category, Tags, Topics, Featured image, and so on). The guide shows `MISSING` for each. Offer to add them. `_context/CLS-tags.md` and `_context/CLS-topics.md` list the allowed values.
- *2–3 CTA blocks (Type A)*: CLS blog posts carry two or three CTA boxes. Offer to add `<!-- CTA: slug -->` tags (slugs below). Ignore this check for Type B pieces.
- *every numbered section has a visual element*: a numbered section is all prose. Suggest a list, table, quote or image; don't invent content.

## Markdown the converter understands

| In the markdown | Becomes |
|---|---|
| Metadata table at the top (see `_templates/`) | the posting guide; not part of the post |
| `# Title` | post title (posting guide step 1) |
| `### Key Takeaways` + bullets | Key Takeaways box, with a table of contents when there are 3+ sections |
| `## N. Heading` | numbered section, linked from the table of contents |
| `## Heading` | section |
| `### What to check:` + list | checklist box |
| `**You're <something> when:** text` | green verdict bar |
| `**Label:**` on its own line + list (repeated) | action plan box with coloured phase labels |
| `### Other subhead` | bold lead-in |
| `- item` / `1. item` | list |
| `> text` | pull quote |
| pipe table, then `*Source: ...*` | table with source line |
| `<!-- CARD: name -->` + **Title** + two-column table + *Sources* | "at a glance" stat card |
| `<!-- CTA: slug -->` | CTA box from `_ctas/<slug>.md` |
| `## FAQ: ...` + `### Question` / answer | FAQ accordion |

**CTA slugs:** `membership`, `fast`, `cls-events`, `cls-savings-program`, `member-voice`, `subscribe-to-mike`.

Templates with the metadata table: `_templates/! MMYY - CLS - Blog - TEMPLATE.md` and `_templates/! MMYY - CLS - Insights - TEMPLATE.md`.

## Type B (Insights / Member Voice): two manual steps

The script doesn't build these yet. Add them to the output exactly as written in `_templates/wpbakery-rules.md`, then run the check again:
1. **Byline block** (rules section 4), right after the opening separator: author, title and the Life Sciences Insights issue link with month and year. If the issue URL or month is missing, ask the user. Don't guess.
2. **Insights CTA** (rules section 10), just before the FAQ, using its exact wording and links.

Preserve a member's wording exactly. Fix only clear typos and conversion damage.

## Don'ts

- Don't edit the files in this skill (`_ctas/`, `_templates/`, `tools/`). This repository is the single shared copy. Changes go to Andrew Moore-Crispin so everyone's converter stays the same.
- Don't add inline `style="..."` anywhere. The site's style.css controls the look.
- Don't put the output in a code block in the chat; deliver the file.

## Optional: preview

`python3 tools/wpb_preview.py "<output>.txt" preview.html` renders a rough local preview using the site CSS in `_reference/`. It's a sanity check, not a substitute for WordPress's own preview.
