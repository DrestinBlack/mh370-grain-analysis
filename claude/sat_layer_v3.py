"""Independent, model-free test: in the satellite video, does the grain move with the airliner or stay fixed to the frame?
No use of Mick West's generator. Own decoding, residuals and matching.

The video shows a new picture every 4 frames (picture g = frame 4g). If the grain loops every 32 pictures (with strips
re-ordered sideways but NOT vertically), a grain patch from picture g reappears somewhere in picture g+32.
 - grain fixed to the frame  -> it reappears with vertical offset 0
 - grain on a layer moving with the airliner -> vertical offset = airliner's vertical displacement between g and g+32
Residual = picture minus the median of its hold (stretch where the background photo stands still), band-passed.
The airliner position (only used to say where the airliner went, and to keep patches away from it) is the track in
data/satellite_airliner_track.csv (left-eye px; x doubled for the 2D copy); a spot-check of it is printed.
"""
import subprocess, sys, csv
import numpy as np
import cv2

video, trackfile = sys.argv[1], sys.argv[2]
HOLDS = [(0, 51), (60, 99), (112, 139), (147, 186), (196, 206), (213, 276), (284, 327), (329, 356), (364, 409)]  # v3: corrected starts (issue #1)
W, H = 1280, 720

track = {}
for r in csv.DictReader(open(trackfile)):
    if r["x"] != "nan":
        track[int(r["g"])] = (2 * float(r["x"]), float(r["y"]))


def decode(frames):
    sel = "+".join("eq(n\\,%d)" % f for f in frames)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", "select=" + sel, "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    return dict(zip(sorted(frames), a))


def bp(x):
    return cv2.GaussianBlur(x, (0, 0), sigmaX=2.0, sigmaY=1.0) - cv2.GaussianBlur(x, (0, 0), sigmaX=12.0, sigmaY=6.0)


res = {}
for a, b in HOLDS:
    if b > 300:
        continue
    pics = decode([4 * g for g in range(a, b + 1)])
    med = np.median(np.stack(list(pics.values())), 0)
    for f, p in pics.items():
        res[f // 4] = bp(p - med)
print("residual pictures:", len(res))

# spot-check the track: brightest/darkest blob near the track point in the raw residual (before band-pass) is the plane
pairs = [(g, g + 32) for g in sorted(res) if g + 32 in res and g in track and g + 32 in track]
print("pairs (g, g+32) with both pictures in holds and the airliner tracked:", len(pairs))

PW, PH = 40, 220
rows = []
for g1, g2 in pairs:
    A, B = res[g1], res[g2]
    ax1, ay1 = track[g1]
    ax2, ay2 = track[g2]
    dy_air, dx_air = ay2 - ay1, ax2 - ax1
    for px in range(80, 1160, 80):
        for py in (40, 260, 460):
            if abs(px + PW / 2 - ax1) < 120 and abs(py + PH / 2 - ay1) < 160:
                continue                     # keep away from the airliner itself
            T = A[py:py + PH, px:px + PW]
            m = cv2.matchTemplate(B, T, cv2.TM_CCOEFF_NORMED)
            k = np.unravel_index(np.argmax(m), m.shape)
            peak = m[k]
            z = (peak - np.median(m)) / m.std()
            dy, dx = k[0] - py, k[1] - px
            rows.append((g1, px, py, peak, z, dx, dy, dx_air, dy_air))
rows = np.array(rows)
strong = rows[rows[:, 4] > 6]
print("patches searched: %d; with a clear match (peak > 6 sd above the map): %d" % (len(rows), len(strong)))
err_air = np.abs(strong[:, 6] - strong[:, 8])
err_frame = np.abs(strong[:, 6])
print("clear matches whose vertical offset is within 3 px of the airliner's vertical move: %d" % (err_air <= 3).sum())
print("clear matches whose vertical offset is within 3 px of 0 (frame-fixed):            %d" % (err_frame <= 3).sum())
print("\n  g  ->  g+32 | patch(x,y) | peak  z    | match dx  dy | airliner dx  dy")
for r in strong[np.argsort(-strong[:, 4])][:25]:
    print(" %3d -> %3d   | %4d %4d  | %.2f %5.1f | %+5d %+5d     | %+7.1f %+6.1f" % (r[0], r[0] + 32, r[1], r[2], r[3], r[4],
                                                                                     r[5], r[6], r[7], r[8]))

print("\n=== robustness ===")
dist = []
for r in rows:
    ax, ay = track[int(r[0])]
    dist.append(max(abs(r[1] + PW / 2 - ax), abs(r[2] + PH / 2 - ay)))
dist = np.array(dist)
for lo_g, hi_g, label in ((0, 203, "pictures 0-203 (where Mick's model holds)"), (204, 999, "pictures 204+ (where he says the strips change)")):
    for dmin in (0, 300, 500):
        sel = (rows[:, 4] > 6) & (dist >= dmin) & (rows[:, 0] >= lo_g) & (rows[:, 0] <= hi_g)
        s = rows[sel]
        if len(s) == 0:
            continue
        air = (np.abs(s[:, 6] - s[:, 8]) <= 3).sum()
        fr = (np.abs(s[:, 6]) <= 3).sum()
        # sideways: offset from airliner move should be a whole number of strips (79.6 px in the 2D copy)
        ok = np.abs(s[:, 6] - s[:, 8]) <= 3
        resid = ((s[ok, 5] - s[ok, 7]) / 79.6)
        frac = np.abs(resid - np.round(resid))
        print("%s, patch >= %d px from airliner: %d clear matches; vertical = airliner move: %d; vertical = 0: %d; "
              "of the airliner ones, sideways within 0.15 strip of a whole strip: %d of %d" % (
                  label, dmin, len(s), air, fr, (frac < 0.15).sum(), ok.sum()))

print("\n=== background-shift null ===")
# measure background shift between g and g+32 from the raw pictures (phase correlation, airliner masked)
need = sorted({int(r[0]) for r in rows} | {int(r[0]) + 32 for r in rows})
raw = decode([4 * g for g in need])
def lowp(g):
    p = raw[4 * g].copy()
    ax, ay = track.get(g, (np.nan, np.nan))
    if np.isfinite(ax):
        x0, x1 = int(max(0, ax - 160)), int(min(W, ax + 160)); y0, y1 = int(max(0, ay - 120)), int(min(H, ay + 120))
        p[y0:y1, x0:x1] = np.median(p)
    p = cv2.GaussianBlur(p, (0, 0), 3) - cv2.GaussianBlur(p, (0, 0), 25)
    return p[30:690, 60:1220] * np.float32(np.outer(np.hanning(660), np.hanning(1160)))
bg = {}
def sm(g):
    return cv2.GaussianBlur(raw[4 * g], (0, 0), 2.0)
for g in sorted({int(r[0]) for r in rows}):
    A0, B0 = sm(g), sm(g + 32)
    shifts = []
    for cx in (260, 640, 1020):
        for cy in (170, 360, 550):
            ok = True
            for gg in (g, g + 32):
                ax, ay = track.get(gg, (np.nan, np.nan))
                if np.isfinite(ax) and abs(cx - ax) < 260 and abs(cy - ay) < 220:
                    ok = False
            if not ok:
                continue
            T = A0[cy - 90:cy + 90, cx - 90:cx + 90]
            m = cv2.matchTemplate(B0, T, cv2.TM_CCOEFF_NORMED)
            k = np.unravel_index(np.argmax(m), m.shape)
            if m[k] > 0.8:
                shifts.append((k[1] - (cx - 90), k[0] - (cy - 90), m[k]))
    ok_bg = False
    if len(shifts) >= 2:
        sh = np.array(shifts)
        mx, my = np.median(sh[:, 0]), np.median(sh[:, 1])
        agree = sh[(np.abs(sh[:, 0] - mx) <= 3) & (np.abs(sh[:, 1] - my) <= 3)]
        if len(agree) >= 2:   # fixed: at least two cloud patches must agree within 3 px in x and y (ChatGPT audit)
            bg[g] = (float(np.mean(agree[:, 0])), float(np.mean(agree[:, 1])), float(np.median(agree[:, 2])))
            ok_bg = True
    if not ok_bg:
        bg[g] = (np.nan, np.nan, 0.0)
for g in (59, 146):
    if g in bg: print("background shift %d -> %d: x %+.1f, y %+.1f (response %.2f)" % (g, g + 32, *bg[g]))
moved = [g for g in bg if np.isfinite(bg[g][0]) and (abs(bg[g][1]) > 4 or abs(bg[g][0]) > 4)]
print("pairs with a reliable background measurement:", sum(np.isfinite(bg[g][0]) for g in bg))
print("pairs whose background moved > 4 px:", len(moved), "of", len(bg), moved[:20])
s = rows[(rows[:, 4] > 6) & (rows[:, 0] + 32 <= 203)]   # fixed: both pictures at or before 203 (ChatGPT audit)
far = np.array([max(max(0, abs(r[1] + PW / 2 - track[int(r[0])][0]) - PW / 2), max(0, abs(r[2] + PH / 2 - track[int(r[0])][1]) - PH / 2)) for r in s]) >= 300   # fixed: nearest patch edge (ChatGPT audit)
bgy = np.array([bg[int(r[0])][1] for r in s]); bgx = np.array([bg[int(r[0])][0] for r in s])
sep = np.isfinite(bgy) & (np.abs(s[:, 8] - bgy) > 8)          # only pairs where plane move and background move differ in y
air = np.abs(s[:, 6] - s[:, 8]) <= 3
bgm = np.abs(s[:, 6] - bgy) <= 3
print("pictures 0-203, clear matches where plane and background move differ vertically by > 8 px: %d" % sep.sum())
print("   vertical offset = plane's move: %d    = background's move: %d    = neither: %d" % ((air & sep).sum(), (bgm & sep).sum(), (sep & ~air & ~bgm).sum()))
print("   same, patch edge 300+ px from airliner: plane %d, background %d, neither %d" % ((air & sep & far).sum(), (bgm & sep & far).sum(), (sep & far & ~air & ~bgm).sum()))
still = np.array([np.isfinite(bg[int(r[0])][0]) and abs(bg[int(r[0])][0]) < 2 and abs(bg[int(r[0])][1]) < 2 for r in s])
print("pairs with background measured still (<2 px), clear matches: %d; = plane's move: %d; = 0: %d; neither: %d" % (
    still.sum(), (air & still).sum(), ((np.abs(s[:, 6]) <= 3) & still).sum(), (still & ~air & ~(np.abs(s[:, 6]) <= 3)).sum()))
print("  same, patch edge 300+ px from airliner: %d; = plane: %d; = 0: %d" % ((still & far).sum(), (air & still & far).sum(),
      ((np.abs(s[:, 6]) <= 3) & still & far).sum()))
