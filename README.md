# docs-kit

The docs site, checks and publishing workflow shared by garthdw's repos. A repo keeps its pages in `docs/`, a short `docs-site/hugo.toml` and its own Vale vocabulary. Everything else comes from this kit, which the repo pins in one line of `docs-site/go.mod`.

The kit provides:

- A [Hugo](https://gohugo.io) module on the [Hextra](https://imfing.github.io/hextra/) theme. Relative `.md` links become page links, and the build fails on a missing page or heading. Relative image paths resolve from the Markdown file's folder, as on GitHub. The table of contents and the previous and next links follow the sidebar. Mermaid diagrams and the primary colour scale take the site's accent. Clicking a diagram shows it as large as the window. The [`kbd` shortcode](#key-bindings) shows key bindings as the reader's platform writes them.
- `scripts/docs-kit`, which lints `docs/` with [Vale](https://vale.sh), checks relative links and Mermaid diagrams, builds the site, and checks that its images resolve.
- The Vale styles: Google's, and the [DocsKit rules](#vale-rules) below.
- A reusable GitHub workflow that checks the docs on each pull request and publishes the site to GitHub Pages on each release.

## Use it in a repo

[`testdata/site`](testdata/site) is a complete example: copy from it.

1. Copy `testdata/site/scripts/docs` to `scripts/docs`. It finds the kit that `docs-site/go.mod` pins and runs `scripts/docs-kit` from it.
2. In `docs-site/hugo.toml`, set `baseURL` to `https://docs.dewet.dev/<repo>/`, import `github.com/garthdw/docs-kit` instead of Hextra, and set `params.accent`:

   ```toml
   [[module.imports]]
   path = "github.com/garthdw/docs-kit"

   # The repo's colour, as HSL. [params.accent.dark] can override any of the three.
   [params.accent]
   hue = 145
   saturation = 45
   lightness = 36
   ```

   Keep `[cascade]`, `[markup.highlight]` and the menus in the site's own `hugo.toml`, as the example does. Hugo merges only `params` from a module.
3. Run `hugo mod get github.com/garthdw/docs-kit@vX.Y.Z` in `docs-site/`.
4. In `.vale.ini`, set `BasedOnStyles = Vale, Google, DocsKit` and drop `Packages`. Add `.vale/styles/Google/` and `.vale/styles/DocsKit/` to `.gitignore`. `scripts/docs` copies them from the kit on each run, so run it once before an editor's Vale plugin can find them.
5. Replace `.github/workflows/docs.yml` with a caller, pinned to the same version as `go.mod`:

   ```yaml
   name: docs
   on:
     pull_request:
       paths: [docs/**, docs-site/**, "*.md", .claude/skills/**, .agents/skills/**, .vale.ini, .vale/**, scripts/docs, .github/workflows/docs.yml]
     release:
       types: [published]
     workflow_dispatch:
       inputs:
         publish:
           description: Publish the site, not only check it.
           type: boolean
           default: true
   permissions:
     contents: read
   jobs:
     docs:
       uses: garthdw/docs-kit/.github/workflows/docs.yml@<commit> # vX.Y.Z
       with:
         publish: ${{ github.event_name == 'release' || (github.event_name == 'workflow_dispatch' && inputs.publish) }}
       permissions:
         contents: read
         actions: read
         pages: write
         id-token: write
   ```

   The workflow fails when the commit and `go.mod`'s version differ, so bump both together. If `main` requires a CI job, check the docs from that job instead of from `pull_request`, so the check always reports: replace `pull_request` with `workflow_call:`, and give `ci.yml` a job that runs `uses: ./.github/workflows/docs.yml` with the same permissions.

`scripts/docs` checks links in `docs/`, the top-level Markdown files, `.claude/skills` and `.agents/skills`, and lints only `docs/`. Site-specific layouts and `assets/css/custom.css` stay in the repo's `docs-site/`, and override the kit's.

## Key bindings

The `kbd` shortcode shows a key combination as macOS writes it on a Mac, and as written elsewhere:

```md
Press {{< kbd "Alt+Space" >}} in any app.            <!-- ⌥Space, or Alt+Space -->
Open the palette with {{< kbd "Mod+Shift+P" >}}.     <!-- ⌘⇧P, or Ctrl+Shift+P -->
Quit with {{< kbd "Ctrl+Alt+Delete" "⌘⌥Esc" >}}.     <!-- the Mac form given outright -->
```

Ctrl, Alt, Shift and Cmd become ⌃, ⌥, ⇧ and ⌘ on a Mac. `Mod` is ⌘ on a Mac and Ctrl elsewhere. A second argument gives the Mac form, for a binding that differs by more than its modifiers. GitHub shows the shortcode as written, not the keys.

## Try a change to the kit

Point a repo at a local checkout, run its checks, then drop the line again:

```sh
cd docs-site && go mod edit -replace github.com/garthdw/docs-kit=/path/to/docs-kit && cd ..
scripts/docs
```

## Release

Tag `vX.Y.Z` on `main`. In each repo, run `hugo mod get github.com/garthdw/docs-kit@vX.Y.Z` in `docs-site/`, and pin the docs workflow to the tag's commit.

## Vale rules

### Spelling

`DocsKit.British` and `DocsKit.BritishEndings` ask for British spelling: colour, behaviour, recognise, analyse. Size, prize and seize keep their `-ize`. Turn off Vale's and Google's own spelling rules, which are American.

### Front matter

`DocsKit.FrontMatter` asks each page to start with front matter that gives its `title`, a one-sentence `description` and its `page_type`: `overview`, `concept`, `guide` or `reference`.

```yaml
---
title: Files
description: Stage, edit, stash and discard the changes in your working tree.
page_type: guide
weight: 10
---
```

### Sentences

`DocsKit.SentenceLength` warns on a sentence of more than 30 words. Split it, or use a list.
