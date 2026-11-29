# Claude rerun artifacts, 29 Nov 2026

Selected records from Claude's archived ZIP: verify PASS stdout, timing, environment versions, input hashes, and eligible-denominator arithmetic. The full original ZIP (including all rerun CSVs, logs, comparison output and alternate-library output) remains in the private research archive. SHA-256 of that ZIP: 16d834c072fedcd10631f6f75fc2590f43dab8750512f228f7188b4d13d1377c.

ChatGPT statically compared original and rerun CSV bytes, and compared early result-table rows by view, mode, interval, distance, case, zmin and tolerance. This did not execute the image-analysis code.

Round 1: 10/12 CSVs identical. Exceptions: left-eye patch and track. 147/4406 peak locations moved by >1 px (Euclidean in recorded coordinate units); track differences reported about 1e-8 px. Alternate environment: both files identical to originals. Round 2: five CSVs identical (background, eleven and three 2D parts); three left-eye parts and results.csv differ; two v1 diagnostic CSVs not rerun. All early clear, air, bg and neither values match in the stored tables. Four secondary round 1 summary rows differ by at most 2. See [key CSV hashes](key_csv_sha256.txt) and [rerun note](../../chatgpt/RERUN_2026-11-29.md).

The archived PASS log pertains to the original verify.sh, not the revised wrapper. The environment manifest lists multiple OpenCV packages in the main environment, a clean headless-only verification environment, and an alternate environment that changes both numerical libraries (and pandas). The comparison does not isolate an individual library.
