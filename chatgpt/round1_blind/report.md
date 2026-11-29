Alex, the drone passed the strip-shuffle test. The satellite passed the moving-grain test in the early footage, with important limits. The same satellite prediction failed after picture 203\.

I wrote new code and used only the three MP4s. I measured the aircraft track from the pictures myself. I knew West’s earlier conclusions and the formula you asked me to test, so this was an independent implementation of a specified test. I haven’t seen Claude’s numbers.

Download the code, raw measurements, aircraft tracks, and reproduction instructions⁠￼

Test 1\. Drone strip shuffle

I sampled 208 frame pairs across frames 0–1488. For each of 44 complete strips in the later frame, I let all 44 strips in the earlier frame compete. The code picked the highest correlation before comparing the winner with the XOR prediction. Of 9,152 searches, 8,856 had a predicted source strip inside the crop.

Test	Exact predicted strip won	Hit rate  
32 frames apart, Gaussian 0.7 minus 3.0 px	5,857 / 8,856	66.14%  
32 frames apart, Gaussian 1.2 minus 4.5 px	6,116 / 8,856	69.06%  
31 frames apart, same prediction, original filter	315 / 8,856	3.56%  
Uniform random choice among 44 strips	201 expected / 8,856	2.27%

The wrong-lag control is more informative than theoretical chance because it uses the actual plane, clouds, compression, and strip-search procedure. Moving the comparison one frame earlier dropped the hit rate from 66.14% to 3.56%.

The most frequent observed signed strip movements, m − n, were \+1 (2,263), −1 (2,181), −3 (593), and \+3 (570), across all 9,152 searches. The formula also identified rarer, larger movements, including exact −31 and \+31 matches four times each. Every winning strip index is in the download.

Two further checks matter:

\* Without rearranging the strips, the mean whole-crop correlation at lag 32 was −0.0221, median −0.0243, on the processed grain residual. On the untreated Cb pictures it was \+0.4017, median \+0.3120. The underlying scene gives the raw pictures considerable similarity. The grain result emerges when you ask where each strip went.  
\* Without using the XOR formula at all, I scanned lags 1–96 on 17 sampled starting frames. The three highest median best-strip scores occurred at 32, 64, and 96, in that order: 0.372, 0.352, 0.252. The strongest other lag was 4 at 0.220.

My conclusion on the drone: The 32-frame period and predicted column swaps are present in the archived pixels. A different band-pass preserved the result. This test says nothing by itself about which software produced the pattern.

Test 2\. Satellite grain motion

I tracked the aircraft using its bright shape, starting from rough positions I marked on a contact sheet. Separately, I took 40 × 220 px patches from a grid across the picture and searched the entire target picture for each patch’s strongest match. The patch search had no knowledge of the aircraft’s motion.

I counted a vertical hit within 5 px. A joint hit also required the sideways displacement, after subtracting the aircraft’s sideways movement, to fall within 5 px of a multiple of 79.6 px. Distance below means the nearest edge of the source patch was at least that far from the aircraft center. The 500+ rows are subsets of the 300+ rows. I kept the strongest match even when it was poor.

2D picture pairs	Distance	Patches	Vertical shift follows plane	Vertical shift near zero	Plane vertical \+ strip sideways  
Both in 0–203	300+ px	1,429	505	34	404  
Both in 0–203	500+ px	701	230	16	177  
Pair crosses 203/204	300+ px	154	45	2	9  
Pair crosses 203/204	500+ px	72	19	0	0  
Both in 204–276	300+ px	350	22	9	1  
Both in 204–276	500+ px	228	15	6	1

What succeeded: In the early footage, 404 distant patches satisfied both motion predictions. Those hits were spread across 83 of 106 picture pairs. At the wrong lag of 31 pictures, on a smaller control sample, only 1 of 363 early patches 300+ px away satisfied both predictions.

What failed: Even early, most unrestricted searches missed. Some expected destinations fall outside the image, and a patch can straddle two grain strips that subsequently separate. Restricting the early 300+ sample to patches whose predicted vertical destination fit on screen gave 404 joint hits out of 942\. After picture 203 the joint prediction essentially disappeared. I did not determine why. These measurements support a signal spread across distant parts of the image, but I would not claim I demonstrated it over the whole frame or throughout the video.

A problem I found with the supplied holds

I checked the supposedly stationary background by matching scene features away from the aircraft. Two early pairs labeled as lying in a single hold had substantial background motion:

Picture pair	Measured background shift (x, y)  
59 → 91	(+39.9, −8.8) px  
146 → 178	(−58.5, −24.0) px

This matters because the broad table allows pairs whose endpoints belong to different holds. For the narrower claim “the grain moves with the aircraft while the background stays still,” the cleanest result is the 23 early same-hold pairs where I independently measured background displacement below 2 px in both axes. Among their 345 patches at 300+ px, 47 followed the plane vertically, 11 matched zero vertical motion, and 38 satisfied the joint prediction. That supports the same conclusion, with appreciably fewer hits than the pooled result.

Attempts to break it

Challenge	What happened  
Could a ghost of the plane left by median subtraction do it?	I required both the source rectangle and its winning destination to stay at least 150 px from every tracked aircraft position in their respective holds. In the early 300+ sample, 241 / 741 still satisfied both predictions. I also removed the hold median from the procedure entirely and used neighboring pictures for scene removal. That gave 83 / 321 joint hits, versus 98 / 321 with the median on the same sample. A median ghost alone is a poor explanation.  
Could the tracking be wrong?	A second locator followed aircraft templates in spatially filtered raw pictures. The two methods differed by a median of 1.03 px horizontally and 0.51 px vertically. They disagreed more near a bright cloud. On the same 1,200 early distant patches with usable templates, the second track gave 340 joint hits versus 371 for the first. Tracking choice affects the count, but the signal survived.  
Does the stereo left eye reproduce it?	Early, at 300+ px, 434 / 1,461 followed the plane vertically, 19 matched zero vertical shift, and 335 satisfied both predictions. At 500+ px, the counts were 165, 12, and 129 out of 762\. Late, there was only 1 joint hit out of 363 at 300+ px and 1 out of 252 at 500+ px. This is a second rendition of the same scene.

The counts describe patch matches. Multiple patches share the same frames and grain, so I would not turn them into odds by treating each patch as an independent trial.

Could genuine imagery produce this?

Yes, if it went through a sufficiently specific processing chain. For example, a system could stabilize genuine imagery on the aircraft, add repeating synthetic grain in those stabilized coordinates, then transform the output back into background coordinates. The grain could then travel with the plane while the clouds appear stationary. That is a possible mechanism. I found no evidence here that such a system was used.

An ordinary grain overlay applied to the finished, background-stationary clip predicts screen-fixed grain. That explanation did poorly in the early footage. My independent finding is that the drone contains the specified deterministic strip shuffle, and the early satellite footage contains distant grain whose displacement follows the aircraft and the strip spacing. Those findings support image processing tied to the aircraft’s motion. They do not, on their own, establish how the underlying aircraft imagery was made.