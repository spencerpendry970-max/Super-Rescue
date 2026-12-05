"""PLANTERA v2 — white distressed metal lettering with monstera / pothos vines.
Flat 4-colour palette (white, mint, deep green, pink) for screen printing.
Usage: python3 generate_plantera_v2.py out.svg
"""
import math, random, sys

W, H = 1800, 900
K = 1.3                      # letter scale
OX0, OY = 0, 170             # letter origin (x computed to centre)
WHITE, MINT, DEEP, PINK, INK = "#f4f1ea", "#b7e2a9", "#5c9a5e", "#ec7fae", "#121212"

h, s = 300, 34

def P_(pts): return pts
LET = {
 'P': (120, f"M0,0 L106,0 L120,14 L120,150 L106,164 L{s},164 L{s},{h} Q{s},{h+80} {s+52},{h+150} Q0,{h+110} 0,{h} Z "
            f"M{s},{s} L{120-s},{s} L{120-s},{164-s} L{s},{164-s} Z"),
 'L': (100, f"M0,0 L{s},0 L{s},{h-s} L100,{h-s} L100,{h} L0,{h} Z"),
 'A': (120, f"M0,{h} L0,22 L22,0 L98,0 L120,22 L120,{h} L{120-s},{h} L{120-s},168 L{s},168 L{s},{h} Z "
            f"M{s},{s} L{120-s},{s} L{120-s},134 L{s},134 Z"),
 'A2': (120, f"M0,{h} L0,22 L22,0 L98,0 L120,22 L120,{h} Q120,{h+110} {120-s-52},{h+150} Q{120-s},{h+80} {120-s},{h} "
             f"L{120-s},168 L{s},168 L{s},{h} Z M{s},{s} L{120-s},{s} L{120-s},134 L{s},134 Z"),
 'N': (118, f"M0,{h} L0,0 L{s+4},0 L{118-s},{h-110} L{118-s},0 L118,0 L118,{h} L{118-s-4},{h} L{s},110 L{s},{h} Z"),
 'T': (124, f"M-6,0 L130,0 L130,{s} L{(124+s)/2},{s} L{(124+s)/2},{h} L{(124-s)/2},{h} L{(124-s)/2},{s} L-6,{s} Z"),
 'E': (104, f"M0,0 L104,0 L104,{s} L{s},{s} L{s},130 L90,130 L90,164 L{s},164 L{s},{h-s} L104,{h-s} L104,{h} L0,{h} Z"),
 'R': (120, f"M0,0 L106,0 L120,14 L120,140 L102,158 L120,{h} L{120-s-2},{h} L{120-s-24},168 L{s},168 L{s},{h} L0,{h} Z "
            f"M{s},{s} L{120-s},{s} L{120-s},134 L{s},134 Z"),
}
word = ['P','L','A','N','T','E','R','A2']
GAP = 18
total = sum(LET[c][0] for c in word) + GAP*(len(word)-1)
x0 = (W - total*K)/2
xs = []; x = 0
for c in word:
    xs.append(x); x += LET[c][0] + GAP
def lx(i, fx=0.5): return x0 + (xs[i] + LET[word[i]][0]*fx)*K   # letter i x at fraction
TOPY, BASEY = OY, OY + h*K
letters = "".join(f'<path transform="translate({x0+xs[i]*K:.1f},{OY}) scale({K})" d="{LET[c][1]}" fill-rule="evenodd"/>'
                  for i, c in enumerate(word))

# ---------- leaves ----------
random.seed(11)
def monstera_defs():
    # heart-shaped leaf, tip up, petiole at bottom; wedge slits knocked out via mask
    outline = "M100,222 C78,236 14,224 6,152 C0,86 40,22 100,4 C160,22 200,86 194,152 C186,224 122,236 100,222 Z"
    slits, veins, holes = [], [], []
    ys = [196, 162, 128, 96, 66]
    for side in (-1, 1):
        for k, ym in enumerate(ys):
            ang = math.radians(28 + k*6)
            dx, dy = side*math.cos(ang), -math.sin(ang)
            px, py = -dy, dx * side * 0 + side*0  # unused
            ix, iy = 100 + side*(26 - k*2), ym
            ox, oy = ix + dx*140, iy + dy*140
            nx, ny = -dy*side, dx*side
            wi, wo = 2.5, 11
            slits.append(f"M{ix+nx*wi:.1f},{iy+ny*wi:.1f} L{ox+nx*wo:.1f},{oy+ny*wo:.1f} L{ox-nx*wo:.1f},{oy-ny*wo:.1f} L{ix-nx*wi:.1f},{iy-ny*wi:.1f} Z")
            if k < len(ys)-1:
                vm = (ym + ys[k+1])/2 + 4
                veins.append(f"M100,{vm+10:.1f} Q{100+side*40:.1f},{vm-8:.1f} {100+side*84:.1f},{vm-38:.1f}")
            if k in (1, 2):
                hx, hy = 100 + side*12, ym - 16
                holes.append(f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="4.5" ry="9" transform="rotate({side*-35} {hx:.1f} {hy:.1f})" fill="#000"/>')
    return f'''
  <mask id="monMask" maskUnits="userSpaceOnUse" x="-40" y="-40" width="280" height="320">
    <rect x="-40" y="-40" width="280" height="320" fill="#fff"/>
    <path d="{' '.join(slits)}" fill="#000"/>
    {''.join(holes)}
  </mask>
  <symbol id="monstera" viewBox="0 0 200 240" overflow="visible">
    <g mask="url(#monMask)">
      <path d="{outline}" fill="{MINT}"/>
      <path d="M100,222 C78,236 14,224 6,152 C0,86 40,22 100,4 C98,80 102,160 100,222 Z" fill="{DEEP}" opacity=".18"/>
      <path d="{' '.join(veins)}" stroke="{DEEP}" stroke-width="2.5" fill="none" stroke-linecap="round"/>
      <path d="M100,224 C97,150 103,70 100,10" stroke="{DEEP}" stroke-width="5" fill="none" stroke-linecap="round"/>
    </g>
    <path d="M100,224 C99,240 102,252 100,268" stroke="{DEEP}" stroke-width="6" fill="none" stroke-linecap="round"/>
  </symbol>
  <symbol id="pothos" viewBox="-60 -120 120 130" overflow="visible">
    <path d="M0,0 C-35,-4 -58,-44 -32,-76 C-20,-92 -6,-98 0,-116 C6,-98 20,-92 32,-76 C58,-44 35,-4 0,0 Z" fill="{MINT}"/>
    <path d="M0,0 C35,-4 58,-44 32,-76 C20,-92 6,-98 0,-116 Z" fill="{DEEP}" opacity=".45"/>
    <path d="M0,-2 C2,-40 -2,-80 0,-110 M0,-30 L-22,-48 M0,-55 L-18,-74 M0,-30 L22,-48 M0,-55 L18,-74" stroke="{DEEP}" stroke-width="3" fill="none" stroke-linecap="round"/>
  </symbol>'''

def mon(x, y, size, rot):
    sc = size/240
    return f'<use href="#monstera" width="200" height="240" transform="translate({x:.1f},{y:.1f}) rotate({rot}) scale({sc:.3f}) translate(-100,-130)"/>'
def pot(x, y, size, rot):
    sc = size/116
    return f'<use href="#pothos" x="-60" y="-120" width="120" height="130" transform="translate({x:.1f},{y:.1f}) rotate({rot}) scale({sc:.3f})"/>'

# ---------- vines ----------
def bez(p, t):
    u = 1-t
    return (u**3*p[0][0]+3*u*u*t*p[1][0]+3*u*t*t*p[2][0]+t**3*p[3][0],
            u**3*p[0][1]+3*u*u*t*p[1][1]+3*u*t*t*p[2][1]+t**3*p[3][1])
def bezd(p, t):
    u = 1-t
    return (3*u*u*(p[1][0]-p[0][0])+6*u*t*(p[2][0]-p[1][0])+3*t*t*(p[3][0]-p[2][0]),
            3*u*u*(p[1][1]-p[0][1])+6*u*t*(p[2][1]-p[1][1])+3*t*t*(p[3][1]-p[2][1]))
def path_d(segs):
    d = "M%.1f,%.1f" % segs[0][0]
    for p in segs: d += " C%.1f,%.1f %.1f,%.1f %.1f,%.1f" % (*p[1], *p[2], *p[3])
    return d
def curl(x, y, r, turns, start, cw=1):
    pts = []
    n = int(40*turns)
    for i in range(n+1):
        t = i/n; a = start + cw*t*turns*2*math.pi; rr = r*(1-t*0.85)
        pts.append((x + rr*math.cos(a), y + rr*math.sin(a)))
    return "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)
def vine(segs, width, leaf_every, leaf_size, curls=()):
    out = [f'<path d="{path_d(segs)}" fill="none" stroke="{DEEP}" stroke-width="{width}" stroke-linecap="round"/>']
    leaves = []
    for p in segs:
        t, side = random.uniform(0.1, leaf_every), 1
        while t < 0.95:
            x, y = bez(p, t); dx, dy = bezd(p, t)
            ang = math.degrees(math.atan2(dy, dx)) + 90 + side*random.uniform(35, 60) - 180*(side < 0)*0
            # stem
            nx, ny = math.cos(math.radians(ang-90)), math.sin(math.radians(ang-90))
            leaves.append(f'<path d="M{x:.1f},{y:.1f} l{nx*14:.1f},{ny*14:.1f}" stroke="{DEEP}" stroke-width="3"/>')
            leaves.append(pot(x+nx*14, y+ny*14, leaf_size*random.uniform(.8, 1.15), ang-90+90))
            side = -side
            t += leaf_every*random.uniform(.75, 1.3)
    for c in curls:
        out.append(f'<path d="{curl(*c)}" fill="none" stroke="{DEEP}" stroke-width="{max(2.5,width*0.6):.1f}" stroke-linecap="round"/>')
    return "\n".join(out + leaves)

L0, R0 = x0, x0 + total*K
MID = (TOPY + BASEY)/2
cx = W/2
back_vine = vine([
    ((L0-40, BASEY-60), (L0+200, BASEY+60), (lx(2), TOPY+60), (lx(3,0.2), MID)),
    ((lx(3,0.2), MID), (lx(4), BASEY+80), (lx(5), TOPY+30), (lx(6,0.6), MID-20)),
    ((lx(6,0.6), MID-20), (lx(7), BASEY+40), (R0+60, TOPY+80), (R0+40, TOPY-30)),
], 5, 0.42, 46, curls=[(R0+40, TOPY-30-18, 18, 1.3, math.pi/2, -1)])
front_vine = vine([
    ((L0+30, TOPY-40), (L0+200, TOPY-120), (lx(1), TOPY+40), (lx(2,0.4), TOPY-10)),
    ((lx(2,0.4), TOPY-10), (lx(3), TOPY-90), (lx(4,0.3), TOPY+60), (lx(4,0.9), TOPY-20)),
    ((lx(4,0.9), TOPY-20), (lx(5,0.8), TOPY-80), (lx(6), TOPY+10), (lx(6,0.9), TOPY-40)),
], 4.5, 0.5, 36, curls=[(L0+30-14, TOPY-40, 14, 1.2, 0, 1), (lx(6,0.9)+12, TOPY-40, 12, 1.2, math.pi, -1)])

bottom_vine = vine([
    ((lx(0,0.6), BASEY+150), (lx(1), BASEY+40), (lx(2), BASEY+150), (cx-60, BASEY+60)),
    ((cx+60, BASEY+60), (lx(5), BASEY+150), (lx(6), BASEY+40), (lx(7,0.4), BASEY+150)),
], 5, 0.38, 50)

back_leaves = "".join([
    mon(lx(2,0.6), BASEY-40, 250, -38),
    mon(lx(5,0.4), BASEY-40, 250, 38),
    mon(lx(0,0.9), BASEY+30, 170, -70),
    mon(lx(7,0.1), BASEY+30, 170, 70),
])
front_leaves = "".join([
    mon(cx-150, BASEY+20, 270, -24),
    mon(cx+150, BASEY+20, 270, 24),
    pot(cx-300, BASEY+120, 70, -115), pot(cx+300, BASEY+120, 70, 115),
])

# ---------- little Plantera bulb peeking out between the centre leaves ----------
BX, BYb, BR = cx, BASEY + 120, 62
teeth = "".join(f'<path d="M{BX-44+i*11},{BYb+2} l5.5,14 l5.5,-14 Z" fill="{WHITE}"/>' for i in range(8))
teeth += "".join(f'<path d="M{BX-38+i*11},{BYb+34} l5.5,-12 l5.5,12 Z" fill="{WHITE}"/>' for i in range(7))
bulb = f'''<g>
  <path d="M{BX},{BYb-BR-6} C{BX-6},{BYb-BR-40} {BX+20},{BYb-BR-70} {BX-10},{BASEY-10}" stroke="{DEEP}" stroke-width="7" fill="none"/>
  <circle cx="{BX}" cy="{BYb}" r="{BR+6}" fill="{INK}"/>
  <circle cx="{BX}" cy="{BYb}" r="{BR}" fill="{PINK}"/>
  <circle cx="{BX-30}" cy="{BYb-34}" r="9" fill="{MINT}"/><circle cx="{BX+22}" cy="{BYb-40}" r="7" fill="{MINT}"/>
  <circle cx="{BX+42}" cy="{BYb-12}" r="6" fill="{MINT}"/><circle cx="{BX-48}" cy="{BYb-6}" r="5" fill="{MINT}"/>
  <circle cx="{BX-4}" cy="{BYb-50}" r="5" fill="{MINT}"/>
  <path d="M{BX-48},{BYb} C{BX-30},{BYb-8} {BX+30},{BYb-8} {BX+48},{BYb} C{BX+44},{BYb+34} {BX+20},{BYb+42} {BX},{BYb+42} C{BX-20},{BYb+42} {BX-44},{BYb+34} {BX-48},{BYb} Z" fill="{INK}"/>
  {teeth}
  <path d="M{BX-26},{BYb-BR+2} L{BX-14},{BYb-BR-16} L{BX},{BYb-BR-2} L{BX+14},{BYb-BR-16} L{BX+26},{BYb-BR+2} Z" fill="{DEEP}"/>
</g>'''

# ---------- distress: cracks + specks knocked out of everything ----------
random.seed(5)
cracks = []
for _ in range(70):
    x, y = random.uniform(L0-80, R0+80), random.uniform(TOPY-120, BASEY+260)
    a = random.uniform(0, 2*math.pi); pts = [(x, y)]
    for _ in range(random.randint(3, 8)):
        a += random.uniform(-0.9, 0.9); l = random.uniform(10, 38)
        x += l*math.cos(a); y += l*math.sin(a); pts.append((x, y))
    cracks.append(f'<path d="M{" L".join(f"{p:.1f},{q:.1f}" for p, q in pts)}" stroke-width="{random.uniform(1.2, 3.2):.1f}"/>')
specks = "".join(f'<circle cx="{random.uniform(L0-80,R0+80):.1f}" cy="{random.uniform(TOPY-120,BASEY+260):.1f}" r="{random.uniform(.6,2.6):.1f}"/>' for _ in range(900))
scuffs = "".join(f'<ellipse cx="{random.uniform(L0,R0):.1f}" cy="{random.uniform(TOPY,BASEY):.1f}" rx="{random.uniform(6,22):.1f}" ry="{random.uniform(1,3):.1f}" transform="rotate({random.uniform(-30,30):.0f})" opacity=".8"/>' for _ in range(0))
splatter = "".join(f'<circle cx="{random.gauss(R0-120,130):.1f}" cy="{random.gauss(TOPY-10,50):.1f}" r="{random.uniform(.8,3):.1f}"/>' for _ in range(70))
splatter += "".join(f'<circle cx="{random.gauss(L0+150,120):.1f}" cy="{random.gauss(BASEY+60,60):.1f}" r="{random.uniform(.8,2.6):.1f}"/>' for _ in range(40))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs>
  {monstera_defs()}
  <mask id="distress" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">
    <rect width="{W}" height="{H}" fill="#fff"/>
    <g stroke="#000" fill="none" stroke-linecap="round" stroke-linejoin="round">{''.join(cracks)}</g>
    <g fill="#000">{specks}</g>
  </mask>
</defs>
<g mask="url(#distress)">
  <g id="back">{back_leaves}{back_vine}</g>
  <g id="letters" fill="{WHITE}" stroke="{INK}" stroke-width="{6/K:.1f}" paint-order="stroke">{letters}</g>
  <g id="front">{front_vine}{bottom_vine}{front_leaves}{bulb}</g>
  <g fill="{WHITE}">{splatter}</g>
</g>
</svg>'''
open(sys.argv[1], "w").write(svg)
