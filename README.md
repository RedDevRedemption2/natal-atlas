# Natal Atlas

An Agent Skill for reproducible natal astrology reports, presentations and offline dashboards. It separates astronomical computations from symbolic, scientifically unvalidated interpretations.

## What it does

- Strict, explicit input contract: no default dates, times, locations, uncertainty, transit windows or language.
- Calculates tropical natal positions, Placidus cusps, angles, aspects, one-minute birth-time sensitivity and selected transit alignments using Swiss Ephemeris/Moshier.
- Provides a detailed production specification for coordinated PDF, editable PowerPoint and self-contained HTML dashboards. **The numerical engine is executable; the host agent authors and renders the three files. This is not a standalone three-format renderer.**

## Install in an agent

Copy the `natal-atlas` directory (the directory containing `SKILL.md`) into your agent's supported skills directory. Consult your host's Agent Skills installation instructions. Ask it to use `natal-atlas` to create the full atlas. It must gather/confirm all inputs first. See https://agentskills.io/specification for the open skill format.

## Run the numerical engine

Python 3.11+; create a virtual environment and install the pinned dependencies:

```sh
python -m venv .venv
# Activate using your shell's virtual environment activation command.
python -m pip install -r requirements.txt
python scripts/calculate.py --input /path/to/your-inputs.json --output /path/to/chart.json
python -m unittest discover -s tests -v
```

The required fields and constraints are in `references/input.schema.json`. All values must be provided explicitly; there is no example configuration that gets silently loaded. The tests use synthetic fixtures only. Do not commit real birth details or generated private reports.

## Limitations

Fixed tropical/Placidus/Moshier methodology; polar latitude exclusion; approximate UT conversion and analytical ephemeris; sampled uncertainty; selected transit alignments only, not exhaustive. Host must have suitable file creation and inspection tools. Astrology is entertainment/reflection, not reliable personality analysis or prediction. See `references/methodology.md`.

## Licensing

Licensed under GNU AGPL-3.0, compatible with the open-source licensing option of Swiss Ephemeris/pyswisseph. Swiss Ephemeris also offers commercial licensing; see https://www.astro.com/swisseph/ and https://github.com/astrorigin/pyswisseph. Third-party dependencies retain their own licenses. No third-party ephemeris data or fonts are bundled. See https://www.gnu.org/licenses/agpl-3.0.html for the license text.
