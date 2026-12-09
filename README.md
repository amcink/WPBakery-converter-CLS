# CLS WPBakery converter (Claude skill)

A Claude skill that turns a finished California Life Sciences blog post, written in markdown, into WPBakery code ready to paste into califesciences.org. Each file opens with a step-by-step posting guide (title, slug, Yoast fields, category, tags, topics, images, pre-flight checks), so you can post without leaving WordPress.

This repository is the one shared copy. Lede (Andrew Moore-Crispin) maintains it, and everyone installs from here, so we all produce the same output.

## Install or update

**Claude on the web or desktop app**
1. Download `cls-wpbakery-converter.zip` from the latest release: Releases (right-hand side of this page) > newest version > Assets.
2. In Claude, open **Settings > Capabilities** and find the **Skills** section.
3. **If you have an older version** (also called `cls-wpbakery-converter`, or `wpbakery-converter`), remove it first so you only have one.
4. Upload the zip.
5. Make sure **code execution** is turned on in the same Settings page. The skill runs small scripts. If it's off or greyed out, your account may be managed by your organization; ask whoever manages it to turn it on.

**Claude Code:** copy the `cls-wpbakery-converter` folder into `~/.claude/skills/`, replacing any older copy.

## Use it

Attach or paste a finished post and ask: *"Convert this to WPBakery."* Claude returns a `.txt` file.

1. Follow the posting guide at the top of the file, step by step.
2. In the Body step, delete everything above the cut line and paste the rest into the WPBakery Classic editor's **Text** tab.

The post templates in `cls-wpbakery-converter/_templates/` show the metadata table that fills in the posting guide. A draft without it still converts; the guide just marks the missing fields.

## Changes and requests

Please don't edit your installed copy. Send changes, such as new CTAs, wording or styles, to Andrew so they go into this repository and reach everyone. If the site's `style.css` changes, send Andrew the new file so the converter stays in step with it.

See [CHANGELOG.md](CHANGELOG.md) for what changed in each version.
