import cv2
import numpy as np

img = cv2.imread(r'C:\new\hku\7606\as1\q4_big.png')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
bw = (gray < 150).astype(np.uint8)

nodes = {
    'X1': (326, 438), 'X2': (326, 918), 'X3': (326, 1398),
    'h1': (1286, 618), 'h2': (1286, 1158),
    'y1': (2126, 618), 'y2': (2126, 1158),
}
R = 148  # node circle radius

def edge_dark_fraction(a, b, sample_step=6):
    """Sample along segment a->b, count dark pixels, return fraction and profile."""
    ax, ay = a; bx, by = b
    n = max(int(np.hypot(bx-ax, by-ay) // sample_step), 2)
    fracs = []
    for t in np.linspace(0, 1, n):
        x, y = int(ax + (bx-ax)*t), int(ay + (by-ay)*t)
        win = bw[max(0,y-2):y+3, max(0,x-2):x+3]
        fracs.append(win.mean())
    return np.array(fracs)

def check_edge(n1, n2, name):
    a, b = nodes[n1], nodes[n2]
    fracs = edge_dark_fraction(a, b)
    # dark fraction over the middle 80%
    n = len(fracs)
    mid = fracs[n//10: -n//10] if n > 10 else fracs
    print(f'{name}: {n1}->{n2}  middle-frac={mid.mean():.3f}  max={fracs.max():.3f}')

print('=== hypothesized feedforward edges (existence check) ===')
for n1, n2, nm in [
    ('X1','h1','E1'), ('X1','h2','E2'), ('X2','h1','E3'), ('X2','h2','E4'),
    ('X3','h1','E5-X3h1?'), ('X3','h2','E6'),
    ('h1','y1','E7'), ('h1','y2','E8'), ('h2','y1','E9'), ('h2','y2','E10'),
]:
    check_edge(n1, n2, nm)

print()
print('=== bias arrow existence check ===')
for n1, n2, nm in [('b1','h1','b1->h1'), ('b1','h2','b1->h2'), ('b2','y1','b2->y1'), ('b2','y2','b2->y2')]:
    # b1 text center ~ (893,1577), b2 text center ~ (1793,1577)
    a = (893,1577) if n1=='b1' else (1793,1577)
    b = nodes[n2]
    fracs = edge_dark_fraction(a, b)
    n = len(fracs)
    mid = fracs[n//10:-n//10] if n > 10 else fracs
    print(f'{nm}: middle-frac={mid.mean():.3f}')

print()
print('=== label-to-edge assignment (perpendicular distance) ===')
labels = {
    '0.15': (804, 437), '0.20': (684, 679), '0.25': (1043, 767), '0.30': (654, 1037),
    '0.10': (803, 1307),
    '0.40': (1704, 588), '0.45': (1494, 797), '0.55': (1914, 844), '0.50': (1703, 1217),
}
edges = [
    ('X1','h1'), ('X1','h2'), ('X2','h1'), ('X2','h2'), ('X3','h1'), ('X3','h2'),
    ('h1','y1'), ('h1','y2'), ('h2','y1'), ('h2','y2'),
]
def point_line_dist(px, py, a, b):
    ax, ay = a; bx, by = b
    vx, vy = bx-ax, by-ay
    L2 = vx*vx + vy*vy
    t = max(0, min(1, ((px-ax)*vx + (py-ay)*vy) / L2))
    return np.hypot(px-(ax+t*vx), py-(ay+t*vy))

for lab, (lx, ly) in labels.items():
    ds = sorted([(point_line_dist(lx, ly, nodes[n1], nodes[n2]), f'{n1}->{n2}')
                 for n1, n2 in edges])
    print(f'{lab}: best {ds[0][1]} d={ds[0][0]:.0f} | 2nd {ds[1][1]} d={ds[1][0]:.0f}')

print()
print('=== small circles around input values (arc check) ===')
for c in [(324, 195, 48), (322, 677, 48), (322, 1157, 48)]:
    cx, cy, r = c
    hits = 0; total = 0
    for ang in np.linspace(0, 2*np.pi, 72, endpoint=False):
        x, y = int(cx + r*np.cos(ang)), int(cy + r*np.sin(ang))
        win = bw[max(0,y-2):y+3, max(0,x-2):x+3]
        total += 1
        hits += 1 if win.mean() > 0.4 else 0
    print(f'circle at ({cx},{cy}) r={r}: arc coverage {hits}/{total}')
