# Independent MH370 grain check
Only the three MP4s from MickWest/MH370-Noise-Generator/videos are input media. The supplied hypotheses, crop, offsets, strip widths, cadence and holds were known. No upstream code, track, generator or render samples were used. The operator knew West's earlier claims, and had previously run his software in a different analysis. This is new measurement code testing specified predictions.
## Reproduce
From the unpacked bundle root, with FFmpeg, Python 3, NumPy, pandas and OpenCV available:
```sh
bash independent/decode.sh /path/to/videos
export OPENBLAS_NUM_THREADS=1
python3 independent/drone.py
python3 independent/drone.py --lags
python3 independent/satellite.py satellite_2d
python3 independent/satellite.py satellite
python3 independent/track_check.py
python3 independent/background.py
python3 independent/details.py
python3 independent/summary.py
```
Raw Y and Cb caches and satellite residuals are recreated locally. CSVs in work are the actual recorded results. Positions are zero-based. The video hashes are in work/sha256.txt. The OpenCV wheel version used was 5.1.0.95, with NumPy 2.3.5 and FFmpeg 7.1.5.
## How to read the files
Drone strip rows identify the target strip n, winning source strip best_m, hypothesized pred_m, and Pearson correlation of the winner. Subtract n from best_m for the signed observed displacement. Use only pred_m between 8 and 51 inclusive for eligible denominators. Lag 31 is scored against the SAME prediction as lag 32. Whole-frame files are processed residual correlations with no shuffling. Lag scan reports each frame pair's median best-strip correlation without using the XOR prediction.
Satellite patch rows record the source x,y and best full-search destination bx,by, rectified to 2D-pixel units. The measured displacement is (bx-x,by-y). plane_dx,plane_dy is the independent locator displacement. Mode median uses hold-median scene removal; wronglag is the 31-picture control; temporal uses neighboring pictures instead of a hold median. The alternate modes sample starts divisible by four. Source grid has 24 positions, with a 25-native-pixel horizontal offset for the stereo grid. Search uses unrestricted normalized template correlation, without an NCC cutoff. Borders and low-contrast regions are possible false matches. Patches that cross a strip boundary may contain separate pieces that shuffle apart; a predicted destination can also leave the image. Distances in the main table are minimum source rectangle-to-aircraft-center distances (nested thresholds); center distances are included for comparison. path_edge is the minimum distance across both rectangles to any tracked plane center in their respective holds. Early means both pictures at or before 203; late means both at or after 204; cross spans the boundary. same_hold lets you require the same hold at both ends. CSV coordinates for different views only compare after scale conversion. The left view is independently measured but is a rendition of the same content.
## Limitations
Only specified holds through 276 were used. Excluded the first partly visible/absent aircraft before picture 13 and the offscreen/entry section before 223 in the last hold. One early locator dropout occurred. The track near the bright cloud at approximately 30-41 is uncertain. The second tracker uses raw spatially filtered aircraft templates and one center from the first tracker per hold, so its localization method is separate, with common reference anchors. The stricter trajectory mask omits untracked positions and does not mask entire contrails. The background check reports median SIFT feature displacements after excluding the aircraft region. Some nominal holds start during a pan. Patch counts share image data and are not binomial trials. Neither test identifies the grain software or the order of every edit.
