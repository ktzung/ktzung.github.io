# Deployment

- Platform: GitHub Pages, existing legacy branch build.
- URL: https://ktzung.github.io/
- Repository: `ktzung/ktzung.github.io`.
- Source: `main`, `/`.
- Runtime variables/secrets: none; static HTML/CSS/JS, local fonts.
- Build source: `python3 scripts/build_site.py`.
- Checks: `python3 scripts/qa_content.py`, `node --check site.js`, browser QA.
- Publish: commit verified files, push `origin/main`, verify `gh api repos/ktzung/ktzung.github.io/pages/builds/latest` reports `built` for the pushed commit.
- Rollback: revert the relevant changes in a new commit and push normally; retain `archive/2026-12-20/`.

The root academic page and `hoc-lieu.html` are the only redesigned pages. Existing project sites under `ktzung.github.io/<project>/` retain their repositories, URLs and published assets. Publication data comes from the existing authored homepage; no external bibliographic enrichment was performed for this interface update.
