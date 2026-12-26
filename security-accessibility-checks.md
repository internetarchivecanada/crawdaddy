# Security and accessibility checks

**Status: passing.** All three checks passed on 2026-12-26 at commit `daf32c15c3`. Nothing is open. Advisory items below are optional.

| | |
|---|---|
| Explorer | https://github.com/internetarchivecanada/crawdaddy |
| Commit | `daf32c15c3` on `explorer-checks` |
| Date | 2026-12-26 |
| Pages checked | `docs/`, `docs/issues.html`, `docs/topics.html`, `docs/people.html`, `docs/writers.html`, `docs/search.html?q=the+who`, `docs/about.html`, `docs/issues/crawdaddy-1976-07-dn-lg-ia.html`, `docs/issues/john-lennon-interview-crawdaddy-1974-03.html`, `docs/topics/reggae.html`, `docs/404.html` |
| Served from | repository root, served locally |
| Live site (headers) | https://internetarchivecanada.github.io/crawdaddy/ |
| Standard | WCAG 2.2 Level AA |
| Security references | OWASP Top 10:2025 and ASVS 5.0.0 |
| Tools | axe-core 4.14.1, html5lib, ruff, bandit, pip-audit, headless Chromium |
| Reviewed by | Claude (claude-sonnet-5-6) via the explorer-checks skill |
| Skill version | 2026.11.30.1 |

## Summary

| Check | Result | Must fix | Needs review | Advisory |
|---|---|---:|---:|---:|
| Code validity | Pass | 0 | 0 | 0 |
| Code security | Pass | 0 | 0 | 1 |
| Accessibility (WCAG 2.2 AA) | Pass | 0 | 0 | 0 |

## Standards met

Checked December 26, 2026 at commit `daf32c15c3`, on the pages listed above:

- **WCAG 2.2 Level AA**: every Level A and AA success criterion, by automated tests and a manual review of each criterion (checklists under each check below).
- **WCAG 2.1 Level AA** and **WCAG 2.0 Level AA**, which WCAG 2.2 includes. 4.1.1 Parsing, dropped from 2.2 but still in 2.0 and 2.1, is covered by the code validity check (no HTML parse errors, no duplicate ids).
- These are the web content requirements of **Section 508** (US federal; WCAG 2.0 AA) and **EN 301 549** clause 9 (WCAG 2.1 AA).
- Security was checked against the OWASP Top 10:2025 risks and ASVS 5.0.0 chapters that apply to an explorer; each finding and checklist item names its category. That is not an ASVS verification at any level.

## What a pass means

Each check combines automated tools with a review of the code and pages against a written checklist. A pass means neither found anything open on the date and commit above. The standards are met as far as those checks can establish: it is a self-assessment, not third-party certification. Automated testing finds a minority of accessibility barriers. Testing with people who use assistive technology is still worth doing, and a change to the explorer needs a re-run.

## Code validity

No open items.

## Code security

No open items.

<details><summary>Manual checklist (9 pass, 0 fail, 12 n/a)</summary>

| Item | Result | Note |
|---|---|---|
| No secrets | pass | Scanner found none; no keys or tokens in code or config. |
| Untrusted data is escaped | pass | build.py passes text through E(); search.js uses textContent; ?q= only goes into input.value. |
| URLs from data are safe | pass | search.js sets href only for https://archive.org/ URLs; build.py builds archive.org links itself. |
| Harvested data is validated | pass | Identifiers must match a pattern, leaf and file are int, category is allowlisted. |
| Third-party code is pinned | n/a | No third-party scripts. |
| No mixed content | pass | Nothing loaded over http. |
| Dependencies are pinned and maintained | n/a | Python standard library only. |
| Dependencies have no known vulnerabilities | n/a | No dependencies. |
| Third parties a visitor's browser contacts | pass | None; CSP limits to self. |
| What Pages publishes | pass | Public repository; docs/ holds pages, covers and the word index only. |
| Server input is validated | n/a | Static site. |
| Response headers reflect no CR or LF | n/a | Static site. |
| Configuration is safe to serve | n/a | Static site. |
| Errors are handled and do not leak | n/a | Static site. |
| Commands built from data | pass | No subprocess calls in the build. |
| Who can write | n/a | No uploads. |
| Fetches of submitted URLs | n/a | No server. |
| Scope of writes | n/a | No uploads. |
| Limits | n/a | No queue. |
| Model output is untrusted | pass | Claude-written index text is escaped like other data. |
| Models are pinned | n/a | No model runs in the site. |

</details>

## Accessibility (WCAG 2.2 AA)

No open items.

<details><summary>Manual checklist (33 pass, 0 fail, 18 n/a)</summary>

| Item | Result | Note |
|---|---|---|
| 1.1.1 Non-text content | pass | Card images are decorative beside text; issue cover has alt; logo has alt. |
| 1.3.1 Info and relationships | pass | Headings step in order on all checked pages. |
| 1.3.2 Meaningful sequence | pass | DOM order matches reading order. |
| 1.4.1 Use of color | pass | Current nav item has an underline bar and aria-current. |
| 1.4.11 Non-text contrast | pass | Focus outline is white on dark backgrounds, blue on light. |
| 1.4.4 Resize text / 1.4.12 Text spacing | pass | Checked at 640px wide and with added text spacing; nothing cut off. |
| 1.4.10 Reflow | pass | No sideways scroll at 320px. |
| 1.4.3 Contrast (minimum) | pass | Solid-colour text pairs checked. |
| 2.4.4 Link purpose | pass | Links name their article, issue or page. |
| 2.4.6 Headings and labels | pass | Headings and labels describe content. |
| 3.1.1 Language of page | pass | lang="en". |
| 2.1.1 Keyboard | pass | Only native links, inputs and buttons. |
| 2.1.2 No keyboard trap | pass | No widgets or embeds. |
| 2.4.1 Bypass blocks | pass | Skip link and landmarks. |
| 2.4.3 Focus order | pass | DOM order; no dynamic focus moves. |
| 2.4.7 Focus visible | pass | Outline appears on every control; its contrast is under 1.4.11. |
| 2.4.11 Focus not obscured | pass | No sticky header or footer. |
| 2.5.8 Target size | pass | Buttons and nav exceed 24px or are spaced; inline links exempt. |
| 1.4.13 Content on hover or focus | n/a | No tooltips or popups. |
| 2.2.2 Pause, stop, hide | n/a | Nothing moves. |
| 3.2.2 On input | pass | No on-change navigation. |
| 3.3.2 Labels or instructions | pass | Search boxes have visible labels. |
| 4.1.2 Name, role, value | pass | Native elements only. |
| 4.1.3 Status messages | pass | Search status uses role=status. |
| 1.2.2 Captions | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 1.2.3 / 1.2.5 Audio description | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 1.4.2 Audio control | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 1.3.3 Sensory characteristics | pass | No sensory-only instructions. |
| 1.3.4 Orientation | pass | No orientation lock. |
| 1.3.5 Identify input purpose | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 1.4.5 Images of text | pass | Text is text; scans and logo excepted. |
| 2.1.4 Character key shortcuts | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 2.2.1 Timing adjustable | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 2.3.1 Three flashes or below threshold | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 2.4.2 Page titled | pass | Every page has a descriptive title. |
| 2.4.5 Multiple ways | pass | Nav lists and search. |
| 2.5.1 Pointer gestures | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 2.5.2 Pointer cancellation | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 2.5.3 Label in name | pass | Names match visible text. |
| 2.5.4 Motion actuation | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 2.5.7 Dragging movements | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 3.1.2 Language of parts | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 3.2.1 On focus | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 3.2.3 Consistent navigation | pass | Same nav order on all pages. |
| 3.2.4 Consistent identification | pass | Same names for same controls. |
| 3.2.6 Consistent help | pass | Feedback link in the footer on every page. |
| 3.3.1 Error identification | pass | Empty results and empty query are stated in text. |
| 3.3.3 Error suggestion | pass | Too-many-results and no-word messages say what to do. |
| 3.3.4 Error prevention (legal, financial, data) | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 3.3.7 Redundant entry | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |
| 3.3.8 Accessible authentication (minimum) | n/a | No such content: no media, timing, gestures, dragging, motion, sign-in, forms that submit data, flashing, shortcuts or other-language passages. |

</details>

<details><summary>Cleared on review (11)</summary>

| Id | Item | Where | Why cleared |
|---|---|---|---|
| `A-92b392` | Elements must meet minimum color contrast ratio thresholds | `/docs/ color-contrast` | Nameplate is #ffd22e on solid #6d0f14 (about 8.8:1) with a dark offset shadow; large bold text, well above 3:1. |
| `A-2a0a40` | Elements must meet minimum color contrast ratio thresholds | `/docs/issues.html color-contrast` | Nameplate is #ffd22e on solid #6d0f14 (about 8.8:1) with a dark offset shadow; large bold text, well above 3:1. |
| `A-b591dd` | Elements must meet minimum color contrast ratio thresholds | `/docs/topics.html color-contrast` | Nameplate is #ffd22e on solid #6d0f14 (about 8.8:1) with a dark offset shadow; large bold text, well above 3:1. |
| `A-b7a053` | Elements must meet minimum color contrast ratio thresholds | `/docs/people.html color-contrast` | Nameplate is #ffd22e on solid #6d0f14 (about 8.8:1) with a dark offset shadow; large bold text, well above 3:1. |
| `A-010537` | Elements must meet minimum color contrast ratio thresholds | `/docs/writers.html color-contrast` | Nameplate is #ffd22e on solid #6d0f14 (about 8.8:1) with a dark offset shadow; large bold text, well above 3:1. |
| `A-91533f` | Elements must meet minimum color contrast ratio thresholds | `/docs/search.html color-contrast` | Nameplate is #ffd22e on solid #6d0f14 (about 8.8:1) with a dark offset shadow; large bold text, well above 3:1. |
| `A-53f44c` | Elements must meet minimum color contrast ratio thresholds | `/docs/about.html color-contrast` | Nameplate is #ffd22e on solid #6d0f14 (about 8.8:1) with a dark offset shadow; large bold text, well above 3:1. |
| `A-a206bf` | Elements must meet minimum color contrast ratio thresholds | `/docs/issues/crawdaddy-1976-07-dn-lg-ia.html color-contrast` | Nameplate is #ffd22e on solid #6d0f14 (about 8.8:1) with a dark offset shadow; large bold text, well above 3:1. |
| `A-7413c9` | Elements must meet minimum color contrast ratio thresholds | `/docs/issues/john-lennon-interview-crawdaddy-1974-03.html color-contrast` | Nameplate is #ffd22e on solid #6d0f14 (about 8.8:1) with a dark offset shadow; large bold text, well above 3:1. |
| `A-3d3f99` | Elements must meet minimum color contrast ratio thresholds | `/docs/topics/reggae.html color-contrast` | Nameplate is #ffd22e on solid #6d0f14 (about 8.8:1) with a dark offset shadow; large bold text, well above 3:1. |
| `A-da3a18` | Elements must meet minimum color contrast ratio thresholds | `/docs/404.html color-contrast` | Nameplate is #ffd22e on solid #6d0f14 (about 8.8:1) with a dark offset shadow; large bold text, well above 3:1. |

</details>

## Fixed since the last run

- `A-8852d9` Page scrolls sideways at 320 px wide
- `A-959ccc` Topic, person and writer pages jump from a level 1 to a level 3 heading
- `A-d77316` Focus outline is hard to see on the dark red header and front-page banner

## Advisory (1)

Optional. These items never block a pass.

| Id | Check | Item | Where | Reference | Suggestion |
|---|---|---|---|---|---|
| `S-83ea71` | security | No x-content-type-options header | `https://internetarchivecanada.github.io/crawdaddy/` | A02:2025 · ASVS V3 | Set it; it stops browsers guessing content types. It has no <meta> form, so on a host that cannot set headers (GitHub Pages) it stays open; the explorer's owners decide whether that matters enough to change host. |

<!-- explorer-checks:state {"passing": true, "date": "2026-12-26", "commit": "daf32c15c399b7f7f07f22dfe77f7b4e99113e97", "open": [], "titles": {}} -->
