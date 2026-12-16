# Sunshine-site follow-up

Updated 2026-12-16 against the published site source and ISO catalogue.

## Verified 2026-12-16

- [x] The current four ISO entries (13.4.8.1.17 Standard, Compact, Performance, and Alpha) match their published release tags, part names/order/sizes, total byte sizes, and `.sha256` assets.
- [x] The browser engine suite passes 20 tests, including malformed metadata, hostile URLs, HTTP failures, truncation/oversize, wrong hashes, and cancellation.

## Verify before the next ISO publication

- [ ] After the next tested ISO is published, regenerate `release.json` from its four artifacts and verify version, part order, byte sizes, SHA-256 values, and download URLs against the release. Preserve the existing browser engine and primary Cloudflare download flow.
- [ ] Exercise the in-page multipart engine against each of the four compression artifacts from a browser on a same-origin-capable host. GitHub asset CORS restrictions may block the browser's direct part requests; confirm the engine reports that clearly and the platform scripts remain available as the tertiary path.
- [ ] Test the Windows download script on a current Windows environment; test the Linux script on a clean environment.
- [ ] Review the Starmap and both language pages after each notable Sun, Moon, installer, or package-support change. The current page describes ten mapped Suns, including preview/online-only entries; only change their readiness labels after installation tests support it.
- [ ] Recheck README link parity and language parity (English and Ukrainian) after release data or feature-page updates.

## Tracked implementation notes

- The site source already includes the browser-only ISO engine and vendored SHA-256 verification code. Keep the Cloudflare button primary, the browser engine secondary, and downloadable platform scripts tertiary.
- Current `release.json` has four latest entries for SunshineOS 13.4.8.1.17 (standard, compact, performance, alpha), dated 2026-12-14. Do not copy these values into a new release until its artifacts are published and verified.
- `suns/` and `uk/suns/` carry current descriptions for Sol, Sirius, Betelgeuse, Capella, Polaris, Canopus, Eirwen, Eliz, Priorus, and Midra. Keep preview labels honest when the shared ISO has not passed the corresponding installation checks.
