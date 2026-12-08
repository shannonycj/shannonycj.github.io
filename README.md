# Chenjie's Lab Notes

A minimal technical research blog built with Hugo and PaperMod, inspired by the quiet, readable layout of [Lilian Weng's blog](https://lilianweng.github.io/).

Production URL: <https://shannonycj.github.io/>.

## Dependencies

- **Hugo 0.171.2**, standard edition (pinned in setup script and workflow).
- **Git**, for the pinned PaperMod submodule. No Go, Sass, Node, or npm installation is required to build the site.
- Browsers load **KaTeX 0.16.22** on `math: true` pages and **Mermaid 11.12.2** on pages containing Mermaid fences, from jsDelivr. These features need internet access; the underlying Markdown remains readable if those assets are unavailable. PaperMod's search library and syntax styles are bundled locally by Hugo.

## Local setup and preview

On Windows, from this repository:

```powershell
./scripts/setup.ps1
./.tools/hugo/hugo.exe server --bind 127.0.0.1 --port 1313 --baseURL http://localhost:1313/ --disableFastRender
```

Open <http://localhost:1313/>. Stop the foreground server with Ctrl+C. Add `--buildDrafts` when you want to preview unfinished writing. If the port is occupied, choose another port and update `--baseURL` to match.

The setup script downloads Hugo into ignored `.tools/`, verifies the release checksum, and initializes the theme. It does not change the system PATH. In environments that restrict executable launches, the Hugo command may need to run outside that sandbox.

On macOS/Linux, install the same Hugo version from the [official release](https://github.com/gohugoio/hugo/releases/tag/v0.171.2), then:

```sh
git submodule update --init --recursive
hugo server --disableFastRender
```

When cloning this project elsewhere, use `git clone --recurse-submodules ...`, or initialize submodules afterward.

## Write an article

Articles live in page bundles: `content/posts/<slug>/index.md`. Put article images next to `index.md` and link them with relative Markdown paths. Use a template:

```powershell
./.tools/hugo/hugo.exe new content --kind study posts/my-paper/index.md
./.tools/hugo/hugo.exe new content --kind experiment posts/my-experiment/index.md
./.tools/hugo/hugo.exe new content --kind engineering posts/my-system/index.md
./.tools/hugo/hugo.exe new content --kind thought posts/my-question/index.md
```

New articles start with `draft: true`. Add a descriptive title, summary, date, tags, and one primary category: **Study**, **Experiments**, **Engineering**, or **Thoughts**. Set `draft: false` only when ready. Future-dated articles are excluded by default. Add `series: [Transformer Notes]` (or any shared name) to connect articles; Hugo generates Series pages automatically. Series lists use newest-first order; read from the earliest date for a sequential introduction.

### Publication and update dates

Every article shows **Published** and **Last updated** in its header and article listings. Keep `date` as the publication date. The update date comes from the most recent Git commit affecting that Markdown file; the deployment workflow fetches full history so a rebuild or theme change does not reset article dates. Uncommitted edits do not change the Git-derived date.

For an editorial override, add `lastmod: 2026-12-08T21:00:00+08:00` to front matter. Without an override or Git history, the date falls back to the publication date. The displayed update date never precedes publication. Do not add a fixed `lastmod` to article archetypes, since it would prevent automatic updates. Undated pages, such as About, show only their last update date.

### Equations and diagrams

Set `math: true` in front matter. Use `$x^2$` or `\(x^2\)` inline, and `$$ ... $$` or `\[ ... \]` for display equations. LaTeX syntax is rendered by KaTeX; a full TeX document/compiler is not included. Escape literal dollar signs as `\$` in math-enabled writing.

Use a fenced `mermaid` block for a diagram; no front matter flag is needed:

````markdown
```mermaid
flowchart LR
    Question --> Experiment --> Observation
```
````

Use fenced language names such as `python`, `yaml`, and `bash` for built-in syntax highlighting and copy buttons. Raw HTML is disabled by default.

## Structure and maintenance

| Location | Purpose |
| --- | --- |
| `hugo.yaml` | Site identity, menus, taxonomies, search, Markdown settings |
| `content/` | Articles and standalone pages |
| `archetypes/` | Reusable article templates |
| `assets/css/extended/lab.css` | Small visual overrides |
| `assets/js/` | Conditional math and diagram initialization |
| `layouts/_partials/` | Homepage introduction and page-specific assets |
| `layouts/_markup/` | Mermaid code-fence hook |
| `themes/PaperMod/` | Upstream theme submodule; do not edit directly |
| `.github/workflows/pages.yaml` | PR builds and main-branch Pages deployment |

Build the production site before publishing:

```powershell
./.tools/hugo/hugo.exe --gc --minify --panicOnWarning
```

Generated `public/`, resources, tools, and preview logs are ignored. Review the home page, all navigation destinations, search, article contents, light/dark switching, math, diagrams, and narrow-screen behavior after layout or dependency changes. Search indexes posts and the About page; utility and taxonomy pages are excluded by PaperMod.

To update PaperMod, explicitly check out a reviewed upstream commit inside `themes/PaperMod`, then commit the changed submodule pointer with the site changes. Rebuild and browser-check the result. Do not run a remote-tracking theme update in CI. To update Hugo, change the version in both `scripts/setup.ps1` and the workflow, reinstall, then verify. Keep math and diagram library pins explicit.

## Publish only after review

1. Review the local preview and check that all published articles are ready to share.
2. Obtain the owner's approval before pushing. Commit source files, `.gitmodules`, and the PaperMod submodule pointer. Never commit `public/` or `.tools/`.
3. In GitHub **Settings → Pages**, select **GitHub Actions** as the source.
4. Push the approved changes to `main`. The workflow builds with pinned Hugo, uploads the static output, and deploys to GitHub Pages. Pull requests build without deploying.
5. Check the Actions result and the live URL. Deployment has not been tested until that first approved run succeeds.

The workflow follows Hugo's [GitHub Pages deployment guidance](https://gohugo.io/host-and-deploy/deploy-to-github-pages/) with build-only PR validation. It uses the repository's root user-site URL, so no project subpath is needed.
