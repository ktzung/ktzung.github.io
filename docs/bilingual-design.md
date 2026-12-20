# Academic profile · Bilingual visual edition

## Design brief

Audience: research collaborators, students and educators. The main task is to identify the researcher, inspect research/publications and find learning materials. The existing academic hierarchy and personal photograph remain, with the visual emphasis on three research areas rather than promotional metrics.

The palette retains navy `#203d55`, blue `#3779a5`, teal `#31847e`, a restrained gold `#c39342` and light paper backgrounds. Serif headings are paired with locally hosted Be Vietnam Pro body text. The dark research illustration is the main contrast element; supporting figures use light surfaces. The first research area spans a row, two related areas share a row, projects use individual topic illustrations, and the resource catalogue has visual category controls and two-column results. Mobile category controls omit decorative thumbnails to keep the resource list reachable. Concept diagrams use `object-fit: contain` so their structure remains intact. Motion is limited to interaction feedback and existing navigation, with a reduced-motion rule.

The implementation applies the shared Frontend Design and UI/UX Pro Max workflow. Fifteen original code-native SVGs are conceptual illustrations, not screenshots or experimental results. No new raster portrait, fake publication cover or benchmark graphic was generated.

## Language contract

The language of each document is explicit (`vi`/`en`), with canonical URLs, reciprocal `hreflang` links and a four-page sitemap. Both pages have native VI/EN anchors, so the language choice works without JavaScript. The English root is `/en/`; its catalogue is `/en/resources.html`. Existing Vietnamese URLs and section IDs are retained.

All content records have stable shared IDs. English translation coverage is strict. Shared facts (authors, years, categories, URLs and graphics) are inherited, while `_source_hashes` prevents silently building a stale translation after Vietnamese source text changes. The build does not translate or bless translations automatically. Interface strings and dynamic result messages are localized together.

Language links preserve page type, section fragment, query, selected year, resource category and the expanded older-publication section. The two languages use the same cross-language search index, including the original and translated titles/metadata. A keyword typed in English therefore continues to find the same record after switching to Vietnamese, and vice versa.

Bibliographic names are not free-translation fields. The verified edition uses the five original English titles, two publisher-supplied English-abstract titles for Vietnamese-language papers, and nine original Vietnamese titles. Six DOIs and corrected author/year/volume/issue/page metadata come from publisher and Crossref records, retained in the verification files. Vietnamese-language papers stay labelled Vietnamese even when the publisher provides an English abstract title. A build guard rejects invented English bibliographic names. No journal ranking, academic qualification or measured performance claim is added. The linked resource websites are external projects and retain their original languages.

## Translation references

Institution names were checked against official institutional pages:

- [Thuyloi University: introduction](https://en.tlu.edu.vn/introduction).
- [HUST School of Information and Communication Technology](https://soict.hust.edu.vn/en/).

“Senior Lecturer” and “PhD Student” render the existing Vietnamese role description. No promotion to a doctoral degree or to PhD candidacy is implied. The first bilingual release inherited the profile bibliography. The verified CV edition now records a separate metadata audit in `docs/publication-verification.md`, with five older records still awaiting a primary source and one contents-title variant explicitly unresolved.

## Verification scope

Static checks validate four-page language metadata, local files/fragments, stable record sets, original citations, author names, both TXT lists, all SVG XML, both archives and identical cross-language search indexes. Negative checks verify rejection of stale profile/resource translations, missing records and blank titles.

Browser checks cover search/year/category filters, empty/reset states, switching languages with active filters, section preservation, older-publication expansion, keyboard switching and mobile menu Escape. All four pages were checked at 320, 375, 768, 844 (landscape), 1024 and 1440 CSS pixels; no horizontal overflow or off-screen language controls were detected. Graphical review included the profile hero, research section, desktop category controls and the mobile masthead. Runtime errors were checked. The native PDF print dialog was not separately rendered into a release artifact.

The previous academic release is preserved as a complete ZIP, including its original source assets. The older four-file archive remains byte-identical. GitHub Pages must finish a build for the exact final commit, followed by a live smoke check, before deployment is reported complete.
