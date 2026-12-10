---
name: natal-atlas
description: Calculate a reproducible Western natal astrology chart and create a coordinated illustrated PDF report, concise PowerPoint presentation, and interactive offline HTML dashboard. Use for birth chart, horoscope, natal analysis, planetary aspects, houses, birth-time sensitivity, or symbolic future transits. Require explicit birth inputs, never infer missing values, and distinguish astronomical calculations from unvalidated astrological interpretations.
compatibility: Python 3.11+ with dependencies in requirements.txt; PDF, PPTX, and HTML authoring tools for finished deliverables.
metadata:
  version: "1.0.0"
---

# Natal Atlas

Produce a polished, reproducible personal atlas for entertainment and reflection. Never use conversation history or inferred personality to make astrological claims appear accurate. Never treat astrology as scientific evidence, a diagnosis, or advice for consequential decisions.

## 1. Input gate — no defaults

Collect and explicitly confirm every field below before calculation. Reuse explicitly supplied values in the current request; ask only for missing or inconsistent values. Do not select defaults, assume Tehran or any other location, substitute noon for unknown time, assume UTC, or silently choose a transit range. The user must confirm approximate-time uncertainty. If a date is provided in a non-Gregorian calendar, convert and verify it, preserve the original in the narrative, and confirm the resulting Gregorian date. For coordinates and historical UTC offset, resolve using a reliable source and ask the user to confirm the resolved values; city-center coordinates must be labeled as such. Never ask for a hospital or precise private address. If time is unknown, explain that this workflow requires a time; do not generate a fabricated full chart.

| Required JSON field | Meaning |
|---|---|
| `birth_date` | Gregorian ISO date, YYYY-MM-DD |
| `birth_time` | Local HH:MM or HH:MM:SS, 24-hour |
| `birthplace` | City, country (display label) |
| `latitude` | Confirmed north-positive decimal degrees |
| `longitude` | Confirmed east-positive decimal degrees |
| `timezone` | Confirmed historical IANA zone identifier |
| `utc_offset` | Confirmed offset at birth, e.g. +02:00, including DST |
| `uncertainty_minutes` | Explicit symmetric ± minutes, integer 0–180; 0 only if user says exact |
| `transit_start` | UTC ISO date inclusive |
| `transit_end` | UTC ISO date exclusive, max ten years from start |
| `output_language` | Explicit requested report/deck/dashboard language |

Use [references/input.schema.json](references/input.schema.json) as the input contract. No field has a default. The fixed methodology is Western tropical zodiac, apparent geocentric Moshier positions, Placidus houses, mean lunar node and the documented aspect orbs; these are method constraints, not inferred user inputs. If the user asks for other systems, do not mislabel these results; explain this version's limits. Placidus polar latitudes (absolute latitude ≥66°) are excluded. Supported years 1800–2399. Resolve DST folds/gaps via explicit offset; reject inconsistent dates.

## 2. Calculate once, use everywhere

Install dependencies in an isolated environment if needed. Run from the skill folder:

```sh
python -m pip install -r requirements.txt
python scripts/calculate.py --input /path/to/inputs.json --output /path/to/chart.json
```

The script is the numerical source of truth. It computes UT Julian day, ΔT, obliquity, local sidereal angle, Ascendant/MC, cusps, ten bodies plus mean node, longitude speeds, retrogrades, houses, five major aspects, one-minute uncertainty samples, and selected future transit alignments. Never substitute invented values. If calculation fails, identify the error; don't claim success. Use full-precision values internally and round consistently for display. Do not label every Saturn alignment a first return without checking history. Read [references/methodology.md](references/methodology.md) for formulas, conventions and caveats.

## 3. Interpret with intellectual honesty

Read [references/editorial-design.md](references/editorial-design.md) before drafting. Build a fresh reading from the calculated chart, not from example placements or a prewritten personal profile. Cover Sun/Moon/Ascendant, personal planets, outer planets (generational), houses, tight aspects, any genuinely detected configurations, symbolic strengths and tensions, relationships, work and reflective transit themes. Explicitly label the interpretation symbolic, not a finding about the person. Do not force a T-square, archetype, or future event. Give alternative manifestations and counterexamples. Avoid career prescriptions, medical claims, financial forecasts, relationship guarantees, and fatalism. Use only a few distinctive patterns with actual angular evidence.

## 4. Generate the three deliverables

Use the host's appropriate artifact creation tools and common chart JSON. This skill supplies the tested calculation engine and production specification; the host agent authors and renders the artifacts. Do not merely produce outlines if the host supports file creation. Follow the design, content and QA contract in [references/editorial-design.md](references/editorial-design.md).

- **PDF:** approximately 10–14 pages; general-reader narrative first, full technical appendix and reproducibility instructions later. Include a legible natal wheel, placements, aspects, houses, uncertainty and future alignments, with citations and scientific limits.
- **PPTX:** approximately 7–9 editable 16:9 slides; succinct, visual, faithful to report; no dense tables or tiny footnotes.
- **HTML:** self-contained offline dashboard, embedded chart JSON, no remote scripts/fonts/telemetry, accessible layout, interactive birth-time slider using precomputed samples, dynamically updated placements/cusps/aspects/wheel, aspect filter, expandable formulas, and selected-chart JSON export. Explicitly label transits as fixed to the central chart unless individually recalculated. Escape all user text and JSON safely; never put untrusted data into HTML via raw interpolation.

If a host cannot render an output, say exactly which artifact is missing and provide only what is verifiably generated. Do not promise future delivery. All three are expected unless the user explicitly narrows the request.

## 5. Verify and deliver

Run `python -m unittest discover -s tests -v`. Inspect the actual generated PDF and slides via rendered previews; check all pages for clipping, overflow, legibility, consistent typography, cross-version agreement and readable diagrams. Test HTML without a network connection, slider at center and endpoints, aspect filter, reset and export; use textContent or safe DOM construction for external values. Check data values against chart JSON. Confirm no secrets, hidden personal information or external dependencies in outputs. Deliver verified file links and disclose input uncertainty, fixed conventions, technical limitations and any missing tests. Never publish user inputs or generated reports without explicit authorization.