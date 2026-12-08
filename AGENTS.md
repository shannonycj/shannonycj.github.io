# Maintenance instructions

## Project

This is Chenjie's personal AI/ML research blog. Use Hugo and PaperMod; keep dependencies and custom code minimal. Preserve a quiet academic layout, readable long-form typography, responsive navigation, and light/dark support.

## Boundaries

- Do not push, publish, or modify remote repository settings without the owner's explicit approval. Preparing and verifying local changes is authorized.
- Do not invent biographical details, completed experiments, benchmark numbers, or personal opinions. Distinguish sample content, plans, source claims, and measured results.
- Preserve user writing. Ask before substantial changes to its meaning.
- Do not edit `themes/PaperMod` directly. Use Hugo extension points in `layouts/` and `assets/`.
- Do not add npm, Go modules, analytics, comments, or a JavaScript framework without a concrete need.
- Do not commit generated `public/`, `.tools/`, preview logs, or resource caches.

## Content conventions

- Use `content/posts/<slug>/index.md`, with colocated media.
- Start from the `study`, `experiment`, `engineering`, or `thought` archetype. New articles are drafts.
- Use one primary category: Study, Experiments, Engineering, or Thoughts. Use tags for concepts and series for connected articles.
- Supply title, date, description/summary, and explicit draft status. Avoid changing published URLs casually.
- Preserve the original publication date when revising a note. Last updated is automatic from Git history; set `lastmod` only for an intentional editorial override. Keep full checkout history in CI, and do not freeze `lastmod` in archetypes.
- Enable equations with `math: true`; use Mermaid fences for diagrams. Leave raw HTML disabled unless a reviewed requirement needs it.
- Cite primary sources when presenting technical claims. Keep assumptions and limitations visible.

## Tools and checks

- Hugo version: **0.171.2**. On Windows run `./scripts/setup.ps1`, then `./.tools/hugo/hugo.exe`; elsewhere use the same version of `hugo`.
- PaperMod is a pinned Git submodule. Initialize with `git submodule update --init --recursive`; updates must be intentional and verified.
- Run `hugo --gc --minify --panicOnWarning` (using the local executable on Windows) after changes.
- Preview with `hugo server --disableFastRender` on loopback. Include `--buildDrafts` only when intended.
- For layout or script changes, verify desktop and mobile, theme persistence, search results, math, Mermaid and diagram redraw after theme changes, syntax highlighting, navigation, taxonomy links, RSS, and 404 behavior.
- Treat code snippets in articles as examples; a successful Hugo build does not test those snippets.
- The GitHub Actions workflow builds PRs and deploys only main-branch pushes/manual runs. Keep the Hugo pin aligned with setup.ps1.

## Communication

Communicate as a senior engineer collaborating with a technical project owner. Before substantial work, state the outcome, approach, and meaningful trade-offs briefly. Give milestone updates explaining significance and what comes next, without narrating routine activity.

For substantial tasks, use concise final sections: Outcome, Key Changes, Design Decisions (when meaningful), Verification, and Next Steps. Distinguish passed checks from unverified behavior. Escalate decisions with significant architecture, scope, cost, security, or compatibility implications; proceed autonomously with routine reversible decisions.
