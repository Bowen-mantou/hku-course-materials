import cv2
import numpy as np

img = cv2.imread(r'C:\new\hku\7606\as1\q4_big.png')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

edges = cv2.Canny(gray, 40, 120)
lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=40,
                        minLineLength=80, maxLineGap=25)
segs = [] if lines is None else [tuple(map(int, l)) for l in lines]
print('raw segments:', len(segs))
for s in segs:
    print(f'  ({s[0]},{s[1]}) -> ({s[2]},{s[3]}) len={np.hypot(s[2]-s[0],s[3]-s[1]):.0f}')

# merge collinear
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
        if abs(A * A2 + B * B2) > 0.998 and abs(C - C2) < 35:
            pts += [(t[0], t[1]), (t[2], t[3])]
            used[j] = True
    pts = np.array(pts)
    vx, vy = -B, A
    proj = pts[:, 0] * vx + pts[:, 1] * vy
    i0, i1 = np.argmin(proj), np.argmax(proj)
    p0, p1 = pts[i0], pts[i1]
    L = np.hypot(*(p1 - p0))
    merged.append((int(p0[0]), int(p0[1]), int(p1[0]), int(p1[1]), L))

print('\nmerged segments:')
for m in sorted(merged, key=lambda s: (s[1] // 250, s[0])):
    print(f'  ({m[0]},{m[1]}) -> ({m[2]},{m[3]}) len={m[4]:.0f}')

# node centers (from OCR + circle detection)
nodes = {
    'X1': (320, 437), 'X2': (320, 918), 'X3': (320, 1398),
    'h1': (1286, 618), 'h2': (1286, 1158),
    'y1': (2126, 618), 'y2': (2126, 1158),
}
print('\nedge association (each merged seg vs node centers):')
for m in sorted(merged, key=lambda s: (s[1] // 250, s[0])):
    seg = (m[0], m[1], m[2], m[3])
    # distance from each endpoint to each node
    res = []
    for nm, (nx, ny) in nodes.items():
        d = min(np.hypot(m[0]-nx, m[1]-ny), np.hypot(m[2]-nx, m[3]-ny))
        res.append((d, nm))
    res.sort()
    print(f'  ({m[0]},{m[1]})->({m[2]},{m[3]}): nearest {res[0][1]} d={res[0][0]:.0f}, then {res[1][1]} d={res[1][0]:.0f}')

# arrowhead detection: short segments near each end of long segments
print('\narrowhead check (short segs within 80px of each end):')
short = [s for s in segs if np.hypot(s[2]-s[0], s[3]-s[1]) < 110]
for m in merged:
    e0 = (m[0], m[1]); e1 = (m[2], m[3])
    n0 = sum(1 for s in short if min(np.hypot(s[0]-e0[0], s[1]-e0[1]), np.hypot(s[2]-e0[0], s[3]-e0[1])) < 80)
    n1 = sum(1 for s in short if min(np.hypot(s[0]-e1[0], s[1]-e1[1]), np.hypot(s[2]-e1[0], s[3]-e1[1])) < 80)
    print(f'  ({m[0]},{m[1]})->({m[2]},{m[3]}): near-end0={n0} near-end1={n1}')
