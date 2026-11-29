import sys, csv, subprocess
import numpy as np
import cv2

video, trackfile = sys.argv[1], sys.argv[2]
W, H = 1280, 720
HOLDS = [(0, 51), (59, 99), (110, 139), (146, 186), (195, 206), (212, 276), (283, 327), (329, 356), (364, 409)]
track = {int(r["g"]): (2 * float(r["x"]), float(r["y"])) for r in csv.DictReader(open(trackfile)) if r["x"] != "nan"}


def pictures(gs):
    sel = "+".join("eq(n\\,%d)" % (4 * g) for g in gs)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", "select=" + sel, "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    return {g: cv2.GaussianBlur(p, (0, 0), 2) for g, p in zip(sorted(gs), a)}


def shift(P, g1, g2):
    found = []
    for cx in (260, 640, 1020):
        for cy in (170, 360, 550):
            if any(g in track and abs(cx - track[g][0]) < 260 and abs(cy - track[g][1]) < 220 for g in (g1, g2)):
                continue
            m = cv2.matchTemplate(P[g2], P[g1][cy - 90:cy + 90, cx - 90:cx + 90], cv2.TM_CCOEFF_NORMED)
            k = np.unravel_index(np.argmax(m), m.shape)
            if m[k] > 0.8:
                found.append((k[1] - (cx - 90), k[0] - (cy - 90)))
    if len(found) < 2:
        return None
    f = np.array(found, float)
    med = np.median(f, 0)
    agree = f[(np.abs(f - med) <= 3).all(1)]
    return agree.mean(0) if len(agree) >= 2 else None


gs = sorted({g for a, b in HOLDS for g in range(max(a - 1, 0), a + 4)} | {g for a, b in HOLDS for g in (b - 1, b, b + 1) if g <= 409})
P = pictures(gs)
print("hold      listed start   background shift (x, y) px for the first pictures         true start   end")
for a, b in HOLDS:
    steps, true_start = [], a
    for g in range(a, a + 3):
        s = shift(P, g, g + 1)
        steps.append("%d->%d %s" % (g, g + 1, "(%+.1f, %+.1f)" % tuple(s) if s is not None else "n/a"))
        if s is not None and np.abs(s).max() > 3 and g + 1 > true_start:
            true_start = g + 1
    end = shift(P, b, b + 1) if b + 1 in P else None
    end_ok = "moves after %d" % b if end is not None and np.abs(end).max() > 3 else "-"
    print("%3d-%3d   %3d   %s   %3d   %s" % (a, b, a, " | ".join(steps), true_start, end_ok))
