---
name: bump-deps
description: Upgrade docs-kit's pins (Hugo, Vale, Hextra, Mermaid and the GitHub Actions in its workflow), verify with the fixture site, release a new tag, and say how the repos that use the kit move to it. Use for /bump-deps or any request to bump, upgrade or update the docs tooling.
---

# Bump dependencies

Run these phases in order, and keep the user posted after each one.

## 1. Start

- Require a clean tree. `git fetch origin`, then branch from `origin/HEAD` as `deps/YYYY-MM-DD`.
- Record the current versions of everything below.

## 2. Bump

Each bullet is its own commit, with the old and new versions in its body.

- **Hugo.** `HUGO_VERSION` in `.github/workflows/docs.yml`, with its SHA-256 from the release's checksums file. Hextra's `hugoVersion.min` must still be met.
- **Vale.** `VALE_VERSION` in `.github/workflows/docs.yml`, with its SHA-256 from the release's checksums file. Read the changelog for rules that changed in the vendored `vale/Google` style; update it from [errata-ai/Google](https://github.com/errata-ai/Google) if it has a release.
- **Hextra.** `hugo mod get -u github.com/imfing/hextra` at the repo root and in `testdata/site/docs-site`. The kit overrides Hextra's `pager.html` and `utils/headings.html`, and hooks into `custom/head-end.html`: diff Hextra's own copies between the two versions and carry over what changed.
- **Mermaid**, in two places that must agree on the major version. `scripts/docs-kit` checks diagrams with `@mermaid-js/mermaid-cli@X`: take its latest (`npm view @mermaid-js/mermaid-cli version`), and read which Mermaid it bundles (`npm view @mermaid-js/mermaid-cli@X dependencies.mermaid`). The sites draw diagrams with the Mermaid in `base` under `[params.mermaid]` in `hugo.toml`: take the newest release of that same major (`npm view 'mermaid@^MAJOR' version`), not Mermaid's latest, which can be a major ahead of the CLI. Update the comments beside both.
- **GitHub Actions.** Update every `uses:` in `.github/` to its latest release, pinned by full commit SHA with a `# vX.Y.Z` comment (`gh api repos/OWNER/REPO/releases/latest`, then `gh api repos/OWNER/REPO/commits/TAG --jq .sha`).
- Leave the `go` lines in the `go.mod` files at Hextra's own minimum: Hugo only uses Go to fetch modules.

## 3. Verify

- `testdata/site/scripts/docs` passes, and `scripts/docs serve` there shows the Mermaid diagram in the accent colour, in light and dark mode.
- Run one consumer against the branch: in its `docs-site/`, `go mod edit -replace github.com/garthdw/docs-kit=<this checkout>`, run its `scripts/docs`, then drop the replace.

## 4. Release

After the PR merges, tag `vX.Y.Z` on `main`. Each repo then bumps through its own `bump-deps` skill: `hugo mod get github.com/garthdw/docs-kit@vX.Y.Z` in `docs-site/`, and its `docs.yml` pinned to the tag's commit. Its docs check fails until both move.
