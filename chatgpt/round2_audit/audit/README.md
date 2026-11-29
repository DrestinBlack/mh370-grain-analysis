# MH370 background motion audit
The independent extraction uses the cached raw pictures, residuals, patch coordinates and track from MH370_independent_grain_check.zip. The three MP4s are the sole media inputs. The unchanged scripts in upload/ are the author's supplied scripts. Their stdout is saved separately from the independent measurements.

To regenerate, unpack this ZIP on top of the previous independent-check directory. After regenerating that bundle's work caches, run from its root:
```sh
python3 audit/recheck.py bg
for view in satellite_2d satellite; do
    for i in 0 1 2; do python3 audit/recheck.py "$view" "$i"; done
done
python3 audit/tabulate.py
```
Only cloud_audit.py and the original supplied satellite script use the upstream track. The independent results use the independently measured track and fixed patch grid from the previous run. All rerun peak coordinates are asserted identical to the earlier run. Stereo predictions for background motion use the 2D scene displacement expressed in equivalent pixel units. The camera comparison uses vertical displacement only.

In results.csv, searched and pairs precede background-quality and vertical-separation filtering. patches_eligible and pairs_eligible follow those filters. clear and clear_pairs follow peak-height filtering; zmin=-999 retains all scores. case=still requires |bgx| and |bgy| <2, while both_possible requires both predicted vertical destinations to fit in the target image. early means both endpoints through picture 203, straddle crosses the boundary, late has both endpoints 204 or later, Claude_early selects by start alone. Distance is Euclidean distance to the nearest edge of the source patch. 0 means the full original sampled set, for which that edge was already at least 120 px away. For the 5-px sensitivity run, a separation greater than 8 can permit small tolerance-window overlap; the overlap field records this.

eleven.csv contains exactly the earlier 11 near-zero matches. old_bgy is the original median feature estimate. bgy is the new consensus measurement. The six per-view patch CSV parts include raw map peak scores and standardized peak heights. background.csv contains the proposed background shift, number of translation-consistent feature matches, candidate count and reliability flag. All independent filtering and score formulae are in the two scripts. claude_cloud_consensus.csv counts the original cloud displacements within 3 px (2D Euclidean) of their reported componentwise median. Cloud consensus is a diagnostic and is separate from the independent feature method.

For the audit of Claude's code, our FFmpeg 7.1.5 rejected the long sum of frame-selector expressions in its final background decode. The original execution and traceback are in claude_satellite.txt. Make an equivalent sequential gray-frame cache, then run the decoder-adjusted replay and cloud diagnostics:
```sh
ffmpeg -y -loglevel error -i /path/to/satellite_2d.mp4 -vf "select='not(mod(n,4))'" -frames:v 277 -fps_mode passthrough -f rawvideo -pix_fmt gray work/claude.gray
python3 audit/replay.py /path/to/satellite_2d.mp4 /path/to/satellite_airliner_track.csv
python3 audit/cloud_audit.py /path/to/satellite_2d.mp4 /path/to/satellite_airliner_track.csv
python3 audit/claude_counts.py
```
The replay changes only the frame retrieval function and saves the grain measurements after the script finishes. The cloud diagnostic instruments the supplied code to retain accepted displacements and records how many agree with the median in 2D and vertically. The primary independent rerun does not use Claude's peak coordinates, cloud measurements, or aircraft track.
