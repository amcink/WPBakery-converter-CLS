# CLS WordPress Tags — Active List

Source: WordPress tag admin export, cleaned. 36 active tags.
Post counts are as of the export date and will drift — treat them as a signal of which tags are load-bearing, not as live data.

| Tag | Slug | Posts |
| --- | --- | --- |
| Advocacy | `advocacy` | 2 |
| AI | `ai` | 9 |
| AI & Digital Health | `ai-digital-health` | 10 |
| Biomanufacturing | `biomanufacturing` | 4 |
| Blog | `blog` | 4 |
| Business Operations & Infrastructure | `business-operations-infrastructure` | 25 |
| Causal learning | `causal-learning` | 1 |
| Cell & Gene Therapy | `cell-gene-therapy` | 2 |
| CEO Statement | `ceo-statement` | 4 |
| CLS | `cls` | 0 |
| Cost Savings | `cost-savings` | 1 |
| CSBA | `csba` | 1 |
| Drug Development & Clinical Research | `drug-development-clinical-research` | 11 |
| Economics | `economics` | 2 |
| FAST | `fast` | 13 |
| FAST California | `fast-california` | 0 |
| Federal Advocacy | `federal-advocacy` | 3 |
| Funding | `funding` | 3 |
| Funding & Investment | `funding-investment` | 2 |
| grants | `grants` | 0 |
| Industry Trends | `industry-trends` | 21 |
| IP | `ip` | 1 |
| IRA | `ira` | 1 |
| Lab Operations & Cost | `lab-operations-cost` | 21 |
| Laboratory | `laboratory` | 7 |
| law | `law` | 1 |
| M&A | `ma` | 1 |
| MedTech | `medtech` | 2 |
| News | `news` | 5 |
| Policy & Regulation | `policy-regulation` | 6 |
| Policy Update | `policy-update` | 1 |
| Research & IP | `research-ip` | 12 |
| SBIR / STTR | `sbir-sttr` | 4 |
| Startup Resources | `startup-resources` | 2 |
| Startups | `startups` | 23 |
| Sustainability | `sustainability` | 7 |

---

## Output format for tagging a post

When tags are requested for a post, deliver them as a **single comma-separated line with HTML-entity ampersands**, ready to paste directly into the WordPress tag field. Example:

```
AI, AI &amp; Digital Health, Drug Development &amp; Clinical Research, Biomanufacturing
```

Rules:

- One line per post. No bullets, no numbering, no code fences needed in chat.
- Write every `&` in a tag name as `&amp;` — this is how WordPress stores them.
- Use tag names exactly as they appear in the table above. Do not invent new tags; if a post needs one that doesn't exist, call it out separately as a new-tag proposal.
- For a batch of posts, give one line per post in publish-date order, labeled by date.

Tags containing `&` (always entity-encoded in output): AI &amp; Digital Health, Business Operations &amp; Infrastructure, Cell &amp; Gene Therapy, Drug Development &amp; Clinical Research, Funding &amp; Investment, Lab Operations &amp; Cost, M&amp;A, Policy &amp; Regulation, Research &amp; IP.

---

## Notes

**High-volume tags** (the working taxonomy): Business Operations & Infrastructure (25), Startups (23), Industry Trends (21), Lab Operations & Cost (21), FAST (13), Research & IP (12), Drug Development & Clinical Research (11), AI & Digital Health (10), AI (9).

**Unused tags** (0 posts): CLS, FAST California, grants.

**Overlapping pairs to resolve** — these look like duplicates rather than distinct concepts:

| Pair | Note |
| --- | --- |
| AI / AI & Digital Health | Both active (9 / 10). Decide whether `ai` is a broad topical tag or should merge into `ai-digital-health`. |
| FAST / FAST California | `fast-california` has 0 posts; the program's formal name. Likely merge into `fast`. |
| Funding / Funding & Investment | 3 / 2 posts. Merge candidates. |
| Startups / Startup Resources | 23 / 2. `startup-resources` may be better as a content-type distinction than a topic. |
| Policy & Regulation / Policy Update | 6 / 1. `policy-update` reads as a content type. |
| IP / Research & IP | 1 / 12. Merge `ip` into `research-ip`. |
| Laboratory / Lab Operations & Cost | 7 / 21. Overlapping scope. |

**Inconsistent casing:** `grants` and `law` are lowercase while every other tag is Title Case.

**Content-type vs. topic:** Blog, News, CEO Statement, and Policy Update describe format rather than subject. Worth deciding whether they belong in the tag taxonomy or as categories.
