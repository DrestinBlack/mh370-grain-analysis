# Changes and errata

## 2026-11-29: pre-publication review by ChatGPT and Claude

- Credit Alex Boge; distinguish his GitHub username from his name.
- Clarify independence, archived media scope, drone denominator, satellite sample selection, late results, track dependency and interpretation. No original analysis code or measured counts changed.
- Add a docstring erratum instead of changing the preserved satellite scripts.
- Correct the verifier runtime to about 5 min 15 s and disclose scope. Fix relative source paths; require recorded upstream commit and input-track hash. Revised wrapper not executed during static review.
- Add selected rerun evidence and refine the library-environment explanation.
- Redact only absolute workspace and runtime prefixes from chatgpt/round2_audit/audit/claude_satellite.txt; original unredacted log remains in the private round 2 archive. No traceback line numbers, measurements or error status changed.
- Original report bodies and analysis scripts remain unchanged. Historical download prompts are explained in the README.
- Before publication, copy the reviewed snapshot to a new private repository with a single clean initial commit. The old repository's Git history contains private metadata; do not make it public.
