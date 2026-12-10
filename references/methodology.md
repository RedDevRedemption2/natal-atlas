# Mathematical and scientific methodology

## Time and ephemeris
Convert civil time to UTC using the explicit IANA zone and historical offset. Use Gregorian Julian day, JD(UT), and report ΔT = TT − UT in seconds (library approximation; UTC is treated as UT for practical chart calculations). For Gregorian Y,M,D, shift January/February to months 13/14 of previous year; A=floor(Y/100), B=2−A+floor(A/4); JD=floor(365.25(Y+4716))+floor(30.6001(M+1))+D+B−1524.5, where D includes the UTC fraction of a day. Use the actual library version. Swiss Ephemeris computes apparent geocentric tropical longitude λ, latitude β and speed dλ/dt. Sign index=floor((λ mod 360)/30); display sign-relative longitude. Negative speed means apparent retrograde. Moshier is an analytical ephemeris; do not claim JPL-level precision or independently verified ephemeris accuracy.

## Observer geometry
Local sidereal angle θ = Greenwich apparent sidereal angle + east longitude (mod 360). The horizon relation for a point with right ascension α and declination δ is sin h = sin φ sin δ + cos φ cos δ cos(θ−α). For an ecliptic point at β=0, sin δ=sin ε sin λ, α=atan2(cos ε sin λ, cos λ). Solve h=0 and choose the eastern intersection for Ascendant; Midheaven is the appropriate upper meridian intersection. Use library Placidus cusps (time-arc division); do not approximate them as equal houses. House membership uses forward modular arc from cusp i to cusp i+1, lower inclusive and upper exclusive. Exclude polar latitudes rather than silently switching systems.

## Angular geometry
Separation d=|((λ₁−λ₂+180) mod 360)−180|. Orb=|d−a|. Major aspects and max orbs (degrees): conjunction 0/8, sextile 60/4, square 90/6, trine 120/6, opposition 180/8. Only the ten planets participate in aspect detection; mean node is shown in placements. The orbs are interpretive conventions, not physical thresholds. A T-square requires an actual opposition and two squares involving the same apex; check all three edges. Do not assert a pattern without checking geometry. Natal wheel: ascendant at left, increasing zodiac longitude counterclockwise, sign boundaries every 30°, actual cusps, labels and legend. Avoid overlaps.

## Uncertainty and future alignments
The script samples each integer minute within the explicit symmetric uncertainty range using elapsed UTC minutes, mapping back to local civil time. Sampling is not a continuous proof of stability; report minute resolution. If a rising sign or cusp changes, show range and conditional readings. Angular wrap must be handled correctly. The transit engine scans the supplied UTC interval using daily sign-change brackets then Brent root-finding on the signed wrapped difference; guards against the ±180° discontinuity. It calculates Saturn to natal Saturn, Saturn opposite natal Sun, and Jupiter to natal Sun. Daily bracketing can miss tangencies or close multiple roots; no claim of exhaustive transit coverage. Report numerical residuals and dates, not guaranteed life events. A root is an angular alignment, not causal evidence. Retrograde can produce multiple passes.

## Evidence and sources
- Swiss Ephemeris: https://www.astro.com/swisseph/ ; Python wrapper: https://github.com/astrorigin/pyswisseph
- IANA historical timezone database: https://www.iana.org/time-zones ; cite source for coordinates separately.
- Carlson, S. (1985). A double-blind test of astrology. Nature 318, 419–425. https://doi.org/10.1038/318419a0
- Hartmann, P., Reuter, M., & Nyborg, H. (2006). The relationship between date of birth and individual differences in personality and general intelligence: A large-scale study. Personality and Individual Differences 40, 1349–1362. https://doi.org/10.1016/j.paid.2005.11.017
- Forer, B. R. (1949). The fallacy of personal validation: A classroom demonstration of gullibility. Journal of Abnormal and Social Psychology 44, 118–123. https://doi.org/10.1037/h0059240

The astronomical positions are mathematically meaningful, but controlled research has not established natal astrology as a reliable predictor of personality or future events. Distinguish subjective resonance from predictive validity; mention Barnum effect, confirmation bias and the value of a blind comparison/control. Cite these sources and label any claims beyond them appropriately.
