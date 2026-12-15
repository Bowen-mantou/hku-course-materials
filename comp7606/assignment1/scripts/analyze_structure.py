import cv2
import numpy as np

img = cv2.imread(r'C:\new\hku\7606\as1\q4_big.png')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
H, W = gray.shape
bw = (gray < 150).astype(np.uint8)

# ---- ASCII art view (downsampled) ----
scale = 20
small = cv2.resize(bw, (W // scale, H // scale), interpolation=cv2.INTER_AREA)
print('ASCII view (dark = #), grid cell ~%d px' % scale)
for row in small:
    print(''.join('#' if v > 60 else ('+' if v > 20 else '.') for v in row))
print()

# ---- circles via contours ----
contours, _ = cv2.findContours(bw, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
print('--- circles (contour circularity) ---')
circs = []
for c in contours:
    A = cv2.contourArea(c)
    if A < 800:
        continue
    P = cv2.arcLength(c, True)
    if P == 0:
        continue
    circ = 4 * np.pi * A / (P * P)
    (x, y), r = cv2.minEnclosingCircle(c)
    if circ > 0.55 and 20 < r < 150:
        circs.append((x, y, r, circ))
for x, y, r, cc in sorted(circs, key=lambda t: (t[1] // 250, t[0])):
    print(f'  center=({x:.0f},{y:.0f}) r={r:.0f} circularity={cc:.2f}')

# ---- lines ----
edges = cv2.Canny(gray, 60, 150)
lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=60,
                        minLineLength=100, maxLineGap=20)
segs = [] if lines is None else [tuple(map(int, l)) for l in lines]
print('--- raw segments ---', len(segs))

def line_eq(seg):
    x1, y1, x2, y2 = seg
    A = y2 - y1; B = x1 - x2; C = x2 * y1 - x1 * y2
    n = np.hypot(A, B)
    return A / n, B / n, C / n

merged = []
used = [False] * len(segs)
for i, s in enumerate(segs):
    if used[i]:
        continue
    A, B, C = line_eq(s)
    pts = [(s[0], s[1]), (s[2], s[3])]
    for j in range(i + 1, len(segs)):
        if used[j]:
            continue
        t = segs[j]
        A2, B2, C2 = line_eq(t)
        if abs(A * A2 + B * B2) > 0.998 and abs(C - C2) < 30:
            pts += [(t[0], t[1]), (t[2], t[3])]
            used[j] = True
    pts = np.array(pts)
    vx, vy = -B, A
    proj = pts[:, 0] * vx + pts[:, 1] * vy
    i0, i1 = np.argmin(proj), np.argmax(proj)
    p0, p1 = pts[i0], pts[i1]
    if np.hypot(*(p1 - p0)) > 150:
        merged.append((int(p0[0]), int(p0[1]), int(p1[0]), int(p1[1])))

print('--- merged long segments ---', len(merged))
for m in sorted(merged, key=lambda s: (s[1] // 250, s[0])):
    print(f'  ({m[0]},{m[1]}) -> ({m[2]},{m[3]})  len={np.hypot(m[2]-m[0],m[3]-m[1]):.0f}')

# arrowhead detection: short segments near ends of long segments
print('--- arrowheads (short segs near long-seg ends) ---')
def seg_dist(a, b):
    (x1, y1, x2, y2), (x3, y3, x4, y4) = a, b
    d1 = min(np.hypot(x1 - x3, y1 - y3), np.hypot(x1 - x4, y1 - y4))
    d2 = min(np.hypot(x2 - x3, y2 - y3), np.hypot(x2 - x4, y2 - y4))
    return min(d1, d2)

short = [s for s in segs if np.hypot(s[2] - s[0], s[3] - s[1]) < 120]
for m in merged:
    ends = [np.array([m[0], m[1]]), np.array([m[2], m[3]])]
    info = []
    for ei, e in enumerate(ends):
        nearby = [s for s in short if min(np.hypot(s[0]-e[0], s[1]-e[1]),
                                          np.hypot(s[2]-e[0], s[3]-e[1])) < 60]
        info.append(len(nearby))
    print(f'  seg ({m[0]},{m[1]})->({m[2]},{m[3]}): short segs near end0={info[0]}, end1={info[1]}')
