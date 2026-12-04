# Work log

- 2026-12-04: Audited the release manifest and Cloudflare ISO worker for part arrays above three entries. The generator selects all `*.iso.partN` assets and sorts numerically; the worker streams every `rel.parts` entry and its range slicing handles cross-part requests. Found the release producer still forced one-digit chunk names (`split -a 1`), which would fail at ten parts. Updated it to two-digit suffixes (up to 99 parts) and added `test/release-parts.sh`; the 20-part naming/order check, shell syntax check, and `git diff --check` passed. No release upload or deployment was run.

- 2026-12-04: Added the Gate Dawn installed-desktop capture from the successful SunshineOS release ISO install/first-boot check to the gallery. Updated the gallery copy and Ukrainian generator. Website changes are prepared locally; GitHub API access failed (DNS unavailable and `gh` reports an invalid token), so deployment remains pending.

- 2026-12-03: Earlier hero animation pass replaced the original horizon sun with a filled disc and eight rays; this was later reverted after review.

- 2026-12-04: The first hero-sun correction used a lower semicircle and three rays. Screenshot review showed it changed the wrong part of the mark; it was superseded by the mirrored glyph work below.

- 2026-12-04: Reverted the custom canvas redraw and timing changes to the original logo animation. Edited only the lower glyph pixels in all intro and loop sprite frames to mirror the original upper half. The upper sprite pixels and animation timing remain unchanged; the halo was untouched. Pixel comparisons confirmed unchanged upper regions and mirrored lower regions. Ukrainian page regenerated; inline JavaScript syntax and `git diff --check` passed.


- 2026-12-04: Added a repeating cycle for only the mirrored lower glyph: wait 10 seconds after the intro finishes, reveal over 1 second, hold 5 seconds, dissolve into moving pixel sparks over 1 second, then wait 10 seconds and repeat. The upper glyph and existing logo animation remain intact; reduced-motion mode shows the complete static glyph. A rendered timing preview confirmed the upper half stays pixel-identical across all phases.

- 2026-12-04: Rolled the hero glyph animation back to its original renderer and sprite sheets from `13aaa9c` after review. Restored the existing intro/loop behavior; retained only the cache-busting version change. Ukrainian page regenerated and inline JavaScript syntax plus `git diff --check` passed.

- 2026-12-04: Added a SunshineOS Store article and product screenshot to sunshineos-site, with a direct button and linked image to https://tak0dan.github.io/sunshine-store/. Verified the store site returns HTTP 200. Added Ukrainian copy and regenerated `uk/index.html`; inline JavaScript syntax, desktop/mobile visual preview, and `git diff --check` passed.
