# Changes and errata

- 2026-11-29: Disable Git line-ending conversion for all files via `.gitattributes` (`* -text`) to preserve byte-for-byte verification across checkouts, including Windows; no renormalization or research changes.

## 2026-11-29: self-contained inputs and one-click verification

- Archive the three videos and Mick West's aircraft-track CSV byte-for-byte from upstream commit `83f8b3daf64a80950811261976aab7ba1c57de0d`, with all four SHA-256 checksums verified.
- Default `verify.sh` to the local archived inputs, retain optional pinned upstream checkout and all checksum and byte-for-byte output comparisons, and allow an explicit output directory for CI artifacts.
- Add GitHub Actions `verify` on pushes and manual dispatch, pinned to Ubuntu 24.04 with FFmpeg 6.1.1 checked, PASS/FAIL summary, and run artifacts.
- Update README reproduction instructions and source credits. No analysis code, measured results or recorded outputs changed.

## 2026-11-29: pre-publication review by ChatGPT and Claude

- Credit Alex Boge; distinguish his GitHub username from his name.
- Clarify independence, archived media scope, drone denominator, satellite sample selection, late results, track dependency and interpretation. No original analysis code or measured counts changed.
- Add a docstring erratum instead of changing the preserved satellite scripts.
- Correct the verifier runtime to about 5 min 15 s and disclose scope. Fix relative source paths; require recorded upstream commit and input-track hash. Revised wrapper not executed during static review.
- Add selected rerun evidence and refine the library-environment explanation.
- Redact only absolute workspace and runtime prefixes from chatgpt/round2_audit/audit/claude_satellite.txt; original unredacted log remains in the private round 2 archive. No traceback line numbers, measurements or error status changed.
- Original report bodies and analysis scripts remain unchanged. Historical download prompts are explained in the README.
- Preserve the original research records in the private archive and keep unnecessary private metadata out of the publication snapshot.
