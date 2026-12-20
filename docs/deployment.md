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

## Bilingual visual edition

The tracked build now emits `/`, `/hoc-lieu.html`, `/en/` and `/en/resources.html`, two publication TXT lists and `sitemap.xml`. English is a complete static build with shared IDs/facts; no runtime translation or API credential is needed. Use `python3 scripts/build_graphics.py` when vector sources change, then `python3 scripts/build_site.py`, `python3 scripts/qa_content.py`, `python3 scripts/qa_bilingual.py` and `node --check site.js` before publishing. Keep both archives intact. After the matching Pages build completes, verify both languages and catalogue pages plus the new English download and graphics on the published host.
