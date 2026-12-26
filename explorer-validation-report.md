# Crawdaddy Explorer: validation report

- Live: https://internetarchivecanada.github.io/crawdaddy/
- Repository: https://github.com/internetarchivecanada/crawdaddy, commit `daf32c1` (local branch `explorer-checks`)
- Date: December 26, 2026. Checker 2026.11.30.1, axe-core 4.14.1.
- Pages checked: front, issues, topics, people, writers, search, about, two issue pages, one topic page, 404.

## Summary

| Category | Must fix | Issues filed |
|---|---:|---|
| Accessibility | 0 (3 fixed) | none |
| Security | 0 | none |
| Code validity | 0 | none |
| Best practices: missing element | not checked (design checker not run) | |

## Findings

All three were fixed on the local branch and passed the re-run.

| What (fixed) | Category | Where | Issue |
|---|---|---|---|
| Front page scrolls 12px sideways at 320px | Accessibility, WCAG 1.4.10 | `docs/assets/style.css`, front-page nameplate | not filed |
| Focus outline hard to see on dark red (about 2.1:1) | Accessibility, WCAG 1.4.11 | `docs/assets/style.css` | not filed |
| Headings skip from level 1 to 3 on topic, person and writer pages | Accessibility, WCAG 1.3.1 | `build/build.py` | not filed |

## Looked at, not failing

Code validity: HTML, JSON and Python checks found nothing. Security: no secrets, third-party code or dependencies; text is escaped and data links go only to archive.org. One advisory: GitHub Pages sends no `x-content-type-options` header. Nameplate contrast, which the tool could not measure, is about 8.8:1.

## Also fixed

- Page search now indexes numbers, short words and common words (not a checker item).

## Could not check

- Testing with a screen reader or other assistive technology.
- The studio redirect page, which is not in this repository.
