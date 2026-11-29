"""Independent, model-free test of the 32-frame repeat with strip swapping in the drone video.
Does NOT use Mick West's generator or any of his code. Own decoding, own band-pass, own matching.

For frame pairs (f, f+32): cut the residual noise of frame f+32 into vertical strips of width 32/3 Cb px
(= 32 grain px at 2/3 scale on a 1920 layer shown in 1280, Cb at half res), and for each strip find which
strip of frame f matches best (same rows, same position inside the strip). Report the strip index difference.
Also: plain correlation of residual(f) vs residual(f+k) for k = 1..64 without any strip rearrangement.
"""
import subprocess, sys
import numpy as np
import cv2

video = sys.argv[1]
W, H = 1280, 720
cw, ch = W // 2, H // 2
X0, Y0, CWID, CHGT = 81, 5, 478, 350
N = 1489

p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-frames:v", str(N), "-f", "rawvideo",
                      "-pix_fmt", "yuv420p", "-"], stdout=subprocess.PIPE)
fs = W * H + 2 * cw * ch
frames = []
while len(frames) < N:
    b = p.stdout.read(fs)
    if len(b) < fs:
        break
    a = np.frombuffer(b, np.uint8)
    u = a[W * H:W * H + cw * ch].reshape(ch, cw).astype(np.float32)
    u = u[Y0:Y0 + CHGT, X0:X0 + CWID]
    bp = cv2.GaussianBlur(u, (0, 0), 0.7) - cv2.GaussianBlur(u, (0, 0), 3.0)
    frames.append(bp)
R = np.stack(frames); del frames
R -= R.mean(0)          # remove static scene + fixed overlay
# temporal high-pass: grain is independent from frame to frame, the scene is not
T = np.zeros_like(R)
T[2:-2] = R[2:-2] - 0.5 * (R[:-4] + R[4:])
# upsample x3 horizontally so that one grain strip = exactly 32 px and the layer x = 3 * Cb x
del R
_cache = {}
def U(i):
    if i not in _cache:
        _cache[i] = cv2.resize(T[i], (CWID * 3, CHGT), interpolation=cv2.INTER_CUBIC)
    return _cache[i]
class _R:
    def __len__(self): return len(T)
    def __getitem__(self, i): return U(i)
R = _R()
print("decoded", len(R), "frames")


def nc(a, b):
    a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))


# 1. lag correlation, no rearrangement
fset = list(range(100, 1400, 37))
print("\nLag correlation of whole residual frames (no strip rearrangement), mean over %d frames:" % len(fset))
for k in [1, 2, 8, 16, 31, 32, 33, 64, 96, 128]:
    print("  lag %3d: %.3f" % (k, np.mean([nc(R[f], R[f + k]) for f in fset if f + k < len(R)])))

# 2. strip matching. Strip boundaries in crop coordinates: Cb x = X0 + i, layer x = 3*(X0+i); boundary where layer x % 32 == 0
sw = 32.0
first = int(np.ceil(3 * X0 / sw))
last = int(np.floor(3 * (X0 + CWID) / sw)) - 1
strips = list(range(first, last + 1))   # fixed: include the last complete strip (ChatGPT audit)           # strip n covers Cb x in [n*sw, (n+1)*sw)
rows = slice(20, 330)


def strip(img, n):
    a = int(n * sw) - 3 * X0 + 3
    b = int((n + 1) * sw) - 3 * X0 - 3     # trim 1 px each side against rounding/blur bleed
    return img[rows, a:b]


print("\nAll %d strips compete for each match." % len(strips))
print("\nStrip matching, frame f+32 strip n vs frame f strip m (best m - n), and XOR prediction d = ((f+36)>>5)^((f+68)>>5):")
agree = tot = 0
import collections
per_d = collections.Counter(); per_d_ok = collections.Counter()
for f in list(range(40, 1440, 23)):
    if f + 32 >= len(R):
        continue
    diffs = []
    scores = []
    for n in strips:
        s = strip(R[f + 32], n)
        cand = {}
        for m in strips:                      # all strips compete (ChatGPT audit)
            t = strip(R[f], m)
            if t.shape == s.shape:
                cand[m] = nc(s, t)
        mbest = max(cand, key=cand.get)
        diffs.append(mbest - n)
        scores.append(cand[mbest])
        # predicted partner: key = n + 8 (since (x+256)>>5 = n + 8); partner key = key ^ d
        d = ((f + 36) >> 5) ^ ((f + 68) >> 5)
        pred = ((n + 8) ^ d) - 8
        tot += 1
        agree += (mbest == pred); per_d[d] += 1; per_d_ok[d] += (mbest == pred)
    d = ((f + 36) >> 5) ^ ((f + 68) >> 5)
    if f % 115 == 40 % 115: print("  f=%4d d=%2d  m-n: %s   median best NCC %.2f" % (f, d, " ".join("%+d" % x for x in diffs[:20]), np.median(scores)))
print("\nStrips whose best match is the XOR-predicted partner: %d of %d (%.1f%%); chance with %d candidates: %.1f%%" % (agree, tot, 100.0 * agree / tot, len(strips), 100.0 / len(strips)))
print("by d:", {d: "%d/%d" % (per_d_ok[d], per_d[d]) for d in sorted(per_d)})
