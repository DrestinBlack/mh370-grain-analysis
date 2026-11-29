Alex, the early satellite result survives the audit, but I would qualify Claude’s “1,003 to 0.” I reproduced that number and found a weakness in how the script decides that it knows the background’s motion. Requiring two cloud patches to agree on the vertical background shift leaves 365 plane-following matches and 0 background-following matches. My independent measurement, using my own aircraft track, patch grid, and background estimator, gave 207 to 0\.

The discrepancy over my earlier 11 zero-shift hits is also resolved. I traced all 11\. Every one fell below Claude’s clear-match threshold.

1\. Audit of Claude’s scripts

Drone. I reproduced 1,617 / 2,623 exact XOR matches and a whole-frame lag-32 correlation of −0.058. The matching procedure is sound on the main question: it picks the best strip from the pixels before comparing the winner to the XOR prediction. West’s \+36 supplies a hypothesis to test. It cannot force a strip to win.

There are two counting issues. An off-by-one error drops the last complete strip, index 51\. Also, 279 of the 2,623 predictions were outside the candidate search, yet count in the denominator. On the searches where the prediction could actually win, the result is 1,617 / 2,344, or 69.0%. The narrower search also offers fewer competing strips, so I would report the search width alongside that percentage.

Satellite. I reproduced Claude’s 1,003 to 0, 110 to 0, 53 to 0, and late 33 / 212\. The supplied script’s long FFmpeg frame-selection expression failed on my installation during the final background decode. I replaced only frame retrieval with a sequential decode. All printed results before that failure matched exactly between the two runs.

The most consequential issue is the cloud measurement. Claude accepts a pair if two or more cloud patches each score above 0.8. It never requires those patches to agree about where the background went. For pictures 89 → 121, the two accepted clouds gave vertical shifts of −263 px and −359 px. The script assigned the background −311 px. Neither cloud measured anything close to that. Across 130 accepted picture pairs, 64 had fewer than two patches within 3 px of the reported vertical shift.

I rescored Claude’s own grain matches while changing only that acceptance rule:

Background measurement required	Clear patches tested	Follow plane	Follow background	Follow neither  
Claude’s original rule	1,788	1,003	0	785  
At least two clouds within 3 px of the reported vertical shift	771	365	0	406  
At least two clouds within 3 px of the reported two-dimensional shift	226	123	0	103

So the weakness matters: an unreliable background estimate can make the background explanation artificially easy to beat. The plane-following result persists when I remove those questionable comparisons.

Three other qualifications affect how I’d describe the evidence:

\* West’s aircraft track helps choose which patches to exclude and supplies the predicted aircraft motion. The grain search still scans the whole destination picture without consulting the track. I found no circular lookup that steers the winning patch toward the predicted location. The advertised visual spot-check of the track, however, is only a comment in the attached script.  
\* “Peak above 6 sd” measures how conspicuous the winner is within its search map. It is not a six-sigma probability. The code takes the maximum over many overlapping positions, and patches from one picture pair share the same motion.  
\* Claude classifies “0–203” using the starting picture. That includes pairs ending after 203\. My early group requires both pictures to be at or before 203\. Claude also measures distance from patch center, while my 300+ cutoff requires the nearest edge to be 300 px away.

2\. Independent rerun against measured background motion

I kept my original aircraft tracks, grain patches, and unrestricted search. I measured background translation from scene features away from the plane, requiring at least six features and at least half the candidate matches to agree within 3 px. Of 106 early picture pairs, 54 met my background-quality and motion-separation criteria. My new background estimate for 59 → 91 was (+39.94, −9.03) px.

The table uses Claude’s peak above 6, ±3 px vertical tolerance, and more than 8 px separation between the aircraft and background predictions.

My 2D footage sample	Clear patches	Follow plane	Follow measured background	Follow neither  
Both pictures through 203, all sampled distances	338	207	0	131  
Same, patch edge 300+ px away	191	89	0	102  
Same, patch edge 500+ px away	83	25	0	58  
Early, background measured still, edge 300+ px away	41	23	0	18  
Both pictures 204–276, all sampled distances	104	0	3	101

The 89 distant early hits span 35 picture pairs. I also checked a possible geometric bias: sometimes one prediction would place a 220-pixel-tall patch partly outside the picture, where it cannot win. Requiring both predicted vertical destinations to fit on screen still gave 55 plane, 0 background, 66 neither at 300+ px. The stereo left eye gave 45 plane, 0 background, 123 neither at that distance, using the corresponding 2D background measurement.

The early effect is reproducible. The late footage does not sustain the same prediction. And “0 background” should always be published with the “neither” column. Plenty of clear peaks matched neither proposed movement.

3\. Why I got 11 zero-shift hits and Claude got zero

I went back to the same 345 patches from my original still-background, 300+ px subset and changed one rule at a time.

Rules on those same patches	Near-zero vertical hits  
Keep every winner, ±5 px	11  
Keep every winner, tighten to ±3 px	7  
Require peak above 6, retain ±5 px	0  
Require peak above 6 and tighten to ±3 px	0

Their peak scores ranged from 3.93 to 5.05. For 7 of the 11, the aircraft’s vertical movement would also have carried the patch partly outside the searchable image. The search still had to return a winner.

The peak-quality threshold alone explains the discrepancy on my data. Tightening the tolerance explains four of the eleven. I found no evidence in those eleven for a second, clearly detected screen-fixed grain pattern.

4\. Can the grain distinguish stabilization from compositing?

The grain alone cannot uniquely distinguish those two editing histories. I checked this with a small pixel experiment. I shifted a scene into aircraft coordinates, added grain, and shifted it back. Then I rendered the same scene with a grain field translated alongside the aircraft. With an integer translation and no lost borders, the largest difference between the two output images was exactly zero.

There’s one useful distinction. If the proposed composite puts grain only inside a tight cutout around the plane, it cannot explain matching grain 500 px away. A wider grain layer moving with the plane can. So can adding grain to the whole image while it is stabilized on the aircraft.

To distinguish those histories, I’d look at the underlying cloud pixels: whether their fine edges undergo the resampling expected from a stabilization round trip, whether image borders show a warp or crop, or whether an independent source photograph matches the background detail. Those are separate measurements. What this audit establishes is the coordinate system the early grain follows. It does not uniquely recover the editing workflow.

Download the audit code, raw patch results, cloud displacements, and all 11 disputed matches⁠￼