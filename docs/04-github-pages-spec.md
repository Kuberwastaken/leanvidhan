# 04. GitHub Pages: how it should look and work

Private repo note: GitHub Pages from a private repo needs a paid plan (GitHub Pro/Team or higher) and the site is still public unless the plan supports private Pages (Enterprise Cloud). (VERIFY at https://docs.github.com/pages.) Until then, build the site locally (`site/dist`) and publish only when the user says so. Do not make the repo public without the user's approval.

Static site, no backend, no tracking. Plain HTML, CSS, small vanilla JS or Astro/11ty. Data loaded from `results/*.json` or a single sqlite via sql.js (wasm). Must work on a phone.

## Pages

1. Home: one line (the Constitution of India as code, checked), five big counts (articles, references checked, rules, faults by grade, amendments replayed), a 60 second "what is this" paragraph, the limits box, links to repo and data downloads.
2. Time machine: date slider 1950 to 2026 and an article picker. Shows the text in force on that date, a diff vs the previous version, the amending Act in the margin, and markers when a provision is omitted or voided by a court. Deep-linkable `#/art/21A?date=2000-01-01`.
3. Article page: text, status badge, amendment history timeline, incoming and outgoing references graph (small), norms, faults, court holdings with quoted words.
4. Amendments: table of all 106 Acts (number, year, enacted, in force, what changed, units touched, disputed/struck flag) and a heat strip of changes per decade. Click opens an Act page.
5. Fault explorer: filter by family, kind, grade, Part. Every row quotes the words, links to the official source, shows the second reading result and a plain "how to read this" note. Grade badges: Proved (green), Mechanical (blue), Official (grey), Reading (amber).
6. Courts: landmark holdings timeline (Golak Nath to 2023) with provisions affected.
7. Article 368 lab: interactive version of the Godel model with the three readings toggle and the theorems listed with their Lean names.
8. Bill linter: pick a demo bill, see instruction by instruction what was applied, findings list, then the revised bill returning empty.
9. Method and limits: pipeline diagram, the four evidence grades, the criticism of the approach (ambiguity can be intended; canons of interpretation; text is not logic) stated plainly.
10. Data: downloads (csv, json, parquet, sqlite, xlsx) with SCHEMA.

## Visual direction

Calm, legal-publication feel, not crypto. Off-white paper background, deep navy text, one accent (saffron `#C8641E`) used sparingly, green only for the Proved badge. Serif for article text (Source Serif 4 or system serif), sans for UI (Inter). Devanagari fallback font (Noto Serif Devanagari) ready for v2. Wide margins, 70ch text column, sticky left rail of Parts and Articles, dark mode. Accessibility: AA contrast, keyboard navigable slider, all charts have a table twin.

## Build

`site/build.py` (or Astro) reads `results/` and writes `site/dist`. GitHub Actions `pages.yml` builds on push to main. Add a `/health` page showing last build time, source hashes and `lake build` status.
