# Work log

- 2026-12-04: Audited the release manifest and Cloudflare ISO worker for part arrays above three entries. The generator selects all `*.iso.partN` assets and sorts numerically; the worker streams every `rel.parts` entry and its range slicing handles cross-part requests. Found the release producer still forced one-digit chunk names (`split -a 1`), which would fail at ten parts. Updated it to two-digit suffixes (up to 99 parts) and added `test/release-parts.sh`; the 20-part naming/order check, shell syntax check, and `git diff --check` passed. No release upload or deployment was run.

- 2026-12-04: Added the Gate Dawn installed-desktop capture from the successful SunshineOS release ISO install/first-boot check to the gallery. Updated the gallery copy and Ukrainian generator. Website changes are prepared locally; GitHub API access failed (DNS unavailable and `gh` reports an invalid token), so deployment remains pending.

- 2026-12-03: Earlier hero animation pass replaced the original horizon sun with a filled disc and eight rays; this was later reverted after review.

- 2026-12-04: The first hero-sun correction used a lower semicircle and three rays. Screenshot review showed it changed the wrong part of the mark; it was superseded by the mirrored glyph work below.

- 2026-12-04: Corrected the hero glyph animation after review. The sprite pixels in the original glyph upper half are retained, and those pixels are reflected across its horizon to draw the lower half over five seconds. Five seconds after completion, both halves break into outward-moving sparks. The halo is unchanged. Ukrainian page regenerated; inline JavaScript syntax, visual frame preview, and `git diff --check` passed.
