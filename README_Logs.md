# Work log

- 2026-12-04: Audited the release manifest and Cloudflare ISO worker for part arrays above three entries. The generator selects all `*.iso.partN` assets and sorts numerically; the worker streams every `rel.parts` entry and its range slicing handles cross-part requests. Found the release producer still forced one-digit chunk names (`split -a 1`), which would fail at ten parts. Updated it to two-digit suffixes (up to 99 parts) and added `test/release-parts.sh`; the 20-part naming/order check, shell syntax check, and `git diff --check` passed. No release upload or deployment was run.

- 2026-12-04: Added the Gate Dawn installed-desktop capture from the successful SunshineOS release ISO install/first-boot check to the gallery. Updated the gallery copy and Ukrainian generator. Website changes are prepared locally; GitHub API access failed (DNS unavailable and `gh` reports an invalid token), so deployment remains pending.

- 2026-12-03: Earlier hero animation pass replaced the original horizon sun with a filled disc and eight rays; this was later reverted after review.

- 2026-12-04: Reworked the hero sun after visual review. The sprite original upper half remains untouched; only pixels below the horizon are redrawn as a lower semicircle with three short rays that grow down and outward during the intro. The static fallback uses the same finished shape, and asset cache version was bumped. Ukrainian page regenerated. Inline JavaScript syntax check, Ukrainian generation, and `git diff --check` passed; a local browser screenshot was captured for review. PR publication is pending.
