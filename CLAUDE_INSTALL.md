# Install Kattour Guardian in Claude (design-first skill)

Kattour Guardian v1.4.0 is a **design-first Agent Skill** for creating, redesigning and reviewing website, web-app and mobile-app interfaces. It covers visual direction, user journeys, responsive components, design systems, accessible interaction and implementation handoff. Security, performance and token efficiency support those design tasks.

The Claude.ai upload ZIP is deliberately **Markdown-only**; it does not contain executable scripts, credentials, API keys or a remote connection. It can guide Claude but cannot grant Claude access to source code or external applications on its own.

## Claude.ai / Claude chat

1. Download `Kattour-Guardian-Design-Claude.zip` from the generated archive or the CI artifact.
2. In [Claude](https://claude.ai/), enable **Create and edit files** (Code execution and file creation) under **Settings > Capabilities**, if the setting is available for your plan and workspace.
3. Open **Customize > Skills**, select `+` > **Create skill** > **Upload a skill**, and choose the ZIP.
4. Enable `kattour-guardian`. The ZIP contains one root `kattour-guardian/` folder with `SKILL.md` and referenced Markdown files.
5. Try: `Use kattour-guardian to redesign my mobile checkout with a coherent design system, working responsive components and an accessibility checklist.`

Use the ZIP itself; do not upload the whole GitHub repository ZIP. Uploading the skill to Claude requires your own Claude account action. A GitHub commit does not automatically install it into Claude.ai.

## Claude Code — project installation

From the cloned Kattour Guardian repository, copy the skill directory to a target project:

```bash
mkdir -p /path/to/your-project/.claude/skills
cp -R skills/kattour-guardian /path/to/your-project/.claude/skills/
```

Or install for your local user across projects:

```bash
mkdir -p ~/.claude/skills
cp -R skills/kattour-guardian ~/.claude/skills/
```

Open or restart Claude Code in the project, then ask for UI work or invoke `/kattour-guardian` if your version exposes it in the command menu.

Claude Code project path: `.claude/skills/kattour-guardian/SKILL.md`. Personal path: `~/.claude/skills/kattour-guardian/SKILL.md`. Local personal skills do not automatically appear in Claude cloud sessions; use the Claude.ai upload or commit a project-local skill for supported cloud workflows.

Optional third-party CLI (requires an appropriate Node environment):

```bash
npx skills add eliaskatt/kattour-guardian --skill kattour-guardian
```

This targets compatible coding agents, **not** Claude.ai's skill upload UI.

## Build and validate the ZIP

```bash
python scripts/build_claude_skill.py --out dist/Kattour-Guardian-Design-Claude.zip
python -m unittest discover -s tests -p test_claude_package.py -v
```

The archive builder validates the 200-character Claude skill description limit, required frontmatter, existing local references and safe ZIP paths. It produces a deterministic Markdown-only archive.

## Limitations

- Claude chooses whether to activate a custom skill based on its description, settings and context; no invocation is guaranteed for every prompt.
- Actual design/implementation capability depends on the Claude surface, available tools and source files you provide.
- No skill automatically verifies its own output is production-ready, accessible or secure; use real browser/device checks and review.
- The prompt-saving strategy avoids repeated context but cannot guarantee a particular token reduction.

Official documentation: [Claude custom skill upload](https://support.claude.com/en/articles/12512180-use-skills-in-claude) · [Claude Code skills](https://code.claude.com/docs/en/skills).


## Optional real Design Audit for Claude Code (v1.2)

The full Claude Code skill-directory installation now includes `scripts/design_audit.py`, `scripts/visual_compare.py`, and `scripts/browser_audit.py`. With Python 3.10+ and opt-in Pillow/Playwright installed, Claude Code can run the local audit against authorized loopback web apps and then fix observed UI regressions in the source files it has permission to edit. See [DESIGN_AUDIT.md](DESIGN_AUDIT.md) and the bundled [visual-validation.md](skills/kattour-guardian/references/visual-validation.md).

**Claude.ai upload is still Markdown-only:** it teaches the workflow but does not install scripts, add browser access or grant file permissions. No integration can promise a visual quality score or perfect accessibility.


## New CSS design-quality workflow in v1.3.0

The Claude Skill ZIP includes [design-quality guidance](skills/kattour-guardian/references/design-quality.md). Claude Code with explicit local browser access may run `browser_audit.py` or `design_audit.py` to identify potential low contrast, tiny text and heading/landmark issues, then verify fixes. Claude.ai's upload-only ZIP cannot execute these tools by itself. Neither mode guarantees WCAG conformance or a subjective design score.


### Composition and layout checks (v1.4)

The Claude.ai upload ZIP includes a design-composition critique reference. A supplied screenshot lets Claude evaluate visible hierarchy, alignment, typography, whitespace, image quality and interaction priorities, separating observations from preferences. Claude Code with permitted local browser access may run `browser_audit.py` and `design_audit.py` for bounded overlap and text-clipping warnings. The ZIP alone cannot execute browsers or access repositories.
