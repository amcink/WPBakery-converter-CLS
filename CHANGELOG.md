# Changelog

## v2.0.1 (December 9, 2026)

- Fix: Claude rejected the v2.0 zip ("path with invalid characters"). The two post templates are renamed to `blog-post-template.md` and `insights-post-template.md`. No change to how posts are converted.

## v2.0 (December 9, 2026)

The converter is now a set of scripts with a checker, so output is the same every time.

**New look, set by the site's style.css (v1.7)**
- Lists, "What to check" boxes, verdict bars, action plans and their phase labels now use CSS classes from the site's stylesheet. Inline styles are gone, so a design change in style.css updates every post built this way.
- Tables, "at a glance" stat cards, source lines and CTA boxes use the classes Katie added in November.
- Each CTA has its own colour class: Membership (teal), FAST (cyan), Events (purple), CLSAdvantage (green), Member Voice (orange), Subscribe to Mike (dark teal).

**New features**
- A posting guide at the top of every file: title, slug, Yoast fields, category, tags, topics, featured image, images to upload, publish date and a pre-flight checklist.
- A checker that catches raw markdown, inline styles, broken markup, missing CTAs and missing metadata before anything is pasted.
- Data tables, stat cards, pull quotes, checklists, verdict bars, action plans and FAQ accordions.
- Topics support, checked against the site's Topics list.

**Known limitation:** for Insights / Member Voice pieces, the byline block and the Insights CTA are added by Claude following the rules, not by the script yet.

## v1.0 (April 2, 2026)

First shared version: a single instruction file, with no scripts.
