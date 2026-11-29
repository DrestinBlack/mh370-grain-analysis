# MH370 Video Grain Analysis and Independent Verification

Independent analysis of grain patterns in the archived 2014 MH370 "orb" videos, including replication and extension of Mick West's findings, original measurement code, raw data, experimental controls and cross-audited results.

[Mick West](https://github.com/MickWest/MH370-Noise-Generator) reported that the grain is the output of the Add Grain / Grain Surgery noise generator. Alex Boge directed an investigation by Claude and ChatGPT using their own measurement code to test specified predictions without running West's generator. The investigation also contributed independent aircraft tracking, additional background-motion and strip-matching controls, and a hold-timing correction that West independently confirmed and adopted. Claude separately reproduced some of West's generator-based tests.

The repository documents both the replication and the additional analysis, including its limitations and results that did not match the predictions.

## Who did this

I picked what to test and directed the two AI assistants. Claude went first; ChatGPT's round 1 was blind to Claude's numbers, not to West's hypotheses. Later rounds deliberately cross-audited the work. Both used the same archived media and West-derived test parameters. I reported the hold-timing problem to Mick West, who confirmed and fixed it. The assistants wrote the analysis code. The results and limitations are documented below. Don't take our word for it: inspect the data and run the tests.

Alex Boge

## Drone: 32-frame strip shuffle

Both analyses test frames 0-1488 of 3,282 in the archived drone video (a 2016 YouTube re-encode, not the original upload). All 44 complete strips compete for the highest correlation before the winner is compared with the XOR prediction.

| Test | Hits / searches | Rate |
| --- | ---: | ---: |
| Claude v2, all searches | 1,677 / 2,684 | 62.5% |
| Claude v2, eligible predictions only | 1,677 / 2,588 | 64.8% |
| ChatGPT, eligible predictions only | 5,857 / 8,856 | 66.1% |
| ChatGPT, same prediction at wrong lag (31) | 315 / 8,856 | 3.6% |

Claude's original denominator includes 96 predictions whose partners fall outside the crop and cannot win; the eligible denominator follows directly from the script's constants. ChatGPT excludes out-of-crop predictions (8,856 eligible of 9,152 searches). The nominal uniform-choice baseline for an eligible prediction is 1/44 = 2.27%; it is not a measured false-positive probability or a binomial significance test. The wrong-lag control is more informative. The tests use different samples.

Sources: [Claude output](claude/results/strip_swap_v2.txt), [denominator arithmetic](evidence/2026-11-29/eligible_denominator.py), [arithmetic output](evidence/2026-11-29/denominator_output.txt), [ChatGPT raw rows](chatgpt/round1_blind/work/drone_main.csv), [round 1 report](chatgpt/round1_blind/report.md).

## Satellite: early moving grain

Among clear matches that follow either predicted vertical motion, all follow the aircraft and none follow the measured background: 123 to 0 (Claude) and 207 to 0 (ChatGPT). Many clear matches follow neither, and their cause is not established.

| Early sample, both endpoints through picture 203 | Aircraft | Background | Neither |
| --- | ---: | ---: | ---: |
| Claude v3, full sampled set, 2D | 123 | 0 | 97 |
| ChatGPT round 2, full sampled set, 2D | 207 | 0 | 131 |
| Claude v3, patch edge 300+ px away, 2D | 47 | 0 | 59 |
| ChatGPT round 2, patch edge 300+ px away, 2D | 89 | 0 | 102 |
| ChatGPT, distant and both predicted vertical destinations fit on screen, 2D | 55 | 0 | 66 |
| ChatGPT, distant, stereo left eye | 45 | 0 | 123 |

These are vertical displacement tests at peak height >6, tolerance 3 px and separation between predictions >8 px. Claude and ChatGPT use different tracks, grids, hold selections, distance metrics and background estimators. Claude v2/v3 used the 2D copy only. ChatGPT also tested the left eye, another rendition of the same source, not an independent observation. The zero counts apply only to these selected matches.

Still-background subsets (background measured to move less than 2 px in both axes):

| Sample | Aircraft | Comparator | Neither |
| --- | ---: | ---: | ---: |
| Claude v3, full sampled set | 110 | 0 (screen-fixed) | 56 |
| Claude v3, patch edge 300+ px | 46 | 0 (screen-fixed) | 32 |
| ChatGPT, patch edge 300+ px | 23 | 0 (measured background) | 18 |

ChatGPT also requires >8 px separation and tests the measured background displacement; Claude's still-background comparator is zero vertical displacement. These are not interchangeable sample definitions.

Claude's satellite code uses West's [aircraft track](https://github.com/MickWest/MH370-Noise-Generator/blob/83f8b3daf64a80950811261976aab7ba1c57de0d/data/satellite_airliner_track.csv) to exclude aircraft regions and calculate predicted motion; the full destination search does not use that prediction to choose the winning match. ChatGPT independently tracked the aircraft ([audit image](chatgpt/round1_blind/work/audit.jpg), [path image](chatgpt/round1_blind/work/path.jpg)). Erratum: the preserved Claude satellite script docstrings say a track spot-check is printed; the spot-check is only a comment, not an implemented output. The scripts are left unchanged.

Sources: [Claude v3 output](claude/results/sat_layer_v3.txt), [ChatGPT results table](chatgpt/round2_audit/audit/results.csv), [round 2 report](chatgpt/round2_audit/report.md).

## After picture 203

The fixed-spacing prediction loses effectiveness where West's model says the strip pattern changes in width and angle. We did not test his revised parameters and neither confirm nor refute that explanation.

ChatGPT round 1: joint aircraft-vertical and horizontal strip-spacing hits fall from 404/1,429 early distant 2D patches to 1/350 late distant patches. Round 2: in the sampled late segment (both endpoints 204-276), 0 aircraft, 3 background and 101 neither out of 104 clear patches (all sampled distances, median residual, peak >6, tolerance 3 px). Claude v3 reports 33 aircraft-vertical hits out of 203 late clear patches, 15 of which also satisfy its horizontal tolerance; these robustness rows classify by starting picture, and its early robustness row includes boundary-crossing pairs. Its primary background-null table requires both endpoints through 203. These are different selections; neither test covers all later footage.

Sources: [round 1 counts](chatgpt/round1_blind/work/counts.txt), [round 2 results](chatgpt/round2_audit/audit/results.csv), [Claude v3 output](claude/results/sat_layer_v3.txt), [West's explanation](https://github.com/MickWest/MH370-Noise-Generator/blob/83f8b3daf64a80950811261976aab7ba1c57de0d/README.md).

## West's tests separately reproduced

Claude reproduced West's drone-search NCC 0.123 versus runner-up 0.031 at frame 994, and paste-check NCC 0.222 versus 0.037 for the frame's own prediction in the 80-110 px zone at frame 1083. Render Test C was not run. These are not whole-video scores. [Recorded output](claude/results/mick_tests_reproduced.txt).

## Limits

- These are implementations of specified hypotheses, not independent discovery or independent datasets. West's geometry, offset, cadence and holds informed the tests.
- The grain evidence supports synthetic grain and processing tied to aircraft motion rather than ordinary sensor noise. It does not uniquely identify software, editing history, or whether the underlying imagery originated with a real aircraft.
- Grain alone cannot distinguish a moving composite layer from genuine imagery stabilized on the aircraft, given synthetic grain, and shifted back.
- Always report neither alongside the zero counts. Peak height above 6 measures how conspicuous the best match is in its search map; it is not a six-sigma probability. Patches sharing frames are not independent trials.
- Claude's stored outputs are stdout summaries, not exhaustive per-patch or per-strip measurements. ChatGPT's original row data are included.

## How the check went

1. Claude reproduced West's tests, then wrote its own v1 measurement code.
2. ChatGPT round 1, blind to Claude's numbers, used its own code and track and detected background motion in nominal holds.
3. Claude changed its control from screen-fixed to measured background motion.
4. ChatGPT round 2 audited Claude's numbers and identified the missing cloud-consensus requirement, an off-by-one strip and restricted strip search.
5. Claude corrected those issues in v2; the qualitative result held.
6. Alex Boge reported a hold-edge scan ([script](claude/hold_edges.py), [output](claude/results/hold_edges.txt)) in [issue #1](https://github.com/MickWest/MH370-Noise-Generator/issues/1). The scan checks the first three adjacent-picture steps and the end transition of each hold; six of nine starts were early by one or two pictures. West confirmed this by two methods and corrected the starts in [commit 2ffcc8f](https://github.com/MickWest/MH370-Noise-Generator/commit/2ffcc8f), crediting Alex Boge under his GitHub username in the [November 29 change log](https://github.com/MickWest/MH370-Noise-Generator/blob/2ffcc8f/CHANGES.md).
7. Claude v3 changed only the hold list and its inline comment. The main counts changed from 123/0/113 to 123/0/97 (fewer unmatched clear peaks); the still-background counts changed from 110/0/55 to 110/0/56. The qualitative conclusion is unchanged.
8. ChatGPT round 5 audited the repository; Claude cross-reviewed it and provided rerun artifacts. This README incorporates both reviews.

## Reproduce

The videos are the archived 2016 YouTube re-encodes, copied byte-for-byte from [Mick West's repository at commit 83f8b3d](https://github.com/MickWest/MH370-Noise-Generator/tree/83f8b3daf64a80950811261976aab7ba1c57de0d); the [video SHA-256 checksums](chatgpt/round1_blind/work/sha256.txt) and the aircraft-track checksum in [verify.sh](verify.sh) are retained. The aircraft track CSV is credited to Mick West.

**Run locally** from this repository's checkout, with Python 3.13, FFmpeg 6.1.1 and Linux-style sha256sum available:

```sh
python3 -m pip install -r requirements.txt
bash verify.sh
```

**Run on GitHub (nothing to install):** Fork this repository > Actions > enable workflows if prompted > verify > Run workflow. The workflow also runs on pushes. The run summary shows PASS/FAIL for the input checks and four comparisons; stdout, stderr and the verification log are available as run artifacts. The runner is pinned to Ubuntu 24.04 and checks FFmpeg 6.1.1 before running.

The verifier checks all three video hashes and the track hash, then compares stdout byte-for-byte for four Claude scripts (drone v2, hold-edge scan, satellite v2/v3). An optional external checkout at the recorded upstream commit is still supported: `bash verify.sh /path/to/MH370-Noise-Generator`. It does not run West's generator tests or ChatGPT's analysis. On Nov 29, 2026 the original verifier passed all four comparisons in a clean environment with FFmpeg 6.1.1, in about 5 min 15 s on a 2-CPU machine ([PASS log](evidence/2026-11-29/verify_PASS_log.txt), [environment](evidence/2026-11-29/environments.txt), [timing](evidence/2026-11-29/verify_log_timestamps.txt)). Claude also ran the revised wrapper on Nov 29, 2026, with all four comparisons passing. Other FFmpeg/library versions may differ.

ChatGPT's code has separate [round 1](chatgpt/round1_blind/independent/README.md) and [round 2](chatgpt/round2_audit/audit/README.md) instructions. Make a separate working directory; copy the contents of round1_blind and round2_audit into that directory (the second report.md can be omitted to avoid overwriting the first). Recreate the caches from round 1 before running round 2. Do not modify the archived originals.

Claude's rerun reproduced the primary reported grain counts. Round 1's left-eye patch and track CSVs differed in the main environment but matched byte-for-byte using the alternate library environment. Round 2's early counts matched in both views; the superseded v1 replay/cloud diagnostics were not rerun. See [rerun note](chatgpt/RERUN_2026-11-29.md) and [evidence summary](evidence/2026-11-29/README.md). The full artifact ZIP is retained in the private research archive.

## Layout

- [Claude v1/v2/v3 scripts and recorded output](claude/): preserved historical versions.
- [ChatGPT round 1](chatgpt/round1_blind/): original report, independent code and recorded data.
- [ChatGPT round 2](chatgpt/round2_audit/): original report, audit code, recorded data and Claude v1 scripts as audited.
- [Rerun evidence](evidence/2026-11-29/): selected original logs, environment and arithmetic, plus archive comparison manifest.
- [Change log](CHANGES.md): editorial corrections and documented privacy redaction.

The preserved reports' original download prompts are historical text; the code and data are available in the corresponding directories above.

## Credits

Alex Boge, research direction and publication; Mick West, original finding, archived videos, aircraft track and confirmation of the hold correction. Code and analysis by Claude (Anthropic) and ChatGPT (OpenAI).

## License

[MIT](LICENSE) for the code, documents and data made for this repository. The archived videos and video frames appearing in images are not covered by this repository's MIT license; the upstream aircraft track is credited to Mick West.
