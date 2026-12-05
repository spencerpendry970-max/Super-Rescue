import math, random, sys
random.seed(7)
W, H = 1800, 1340
S = 36       # stroke thickness
LH = 240     # letter height
TOP = 190    # baseline top of letters
out = []

def poly(pts, dx, dy):
    return "M" + " L".join(f"{x+dx:.1f},{y+dy:.1f}" for x, y in pts) + " Z"

def letters():
    h, s = LH, S
    L = {}
    w = 140
    # P with long descending spike stem
    L['P'] = (w, [[(0,0),(w-22,0),(w,22),(w,118),(w-22,140),(s,140),(s,h+70),(s/2,h+110),(0,h+70)],
                  [(s,s),(w-s,s),(w-s,140-s),(s,140-s)]])
    w = 120
    L['L'] = (w, [[(0,0),(s/2,-34),(s,0),(s,h-s),(w,h-s),(w+18,h),(0,h)]])
    w = 140
    L['A'] = (w, [[(0,h),(0,24),(24,0),(w-24,0),(w,24),(w,h),(w-s,h),(w-s,142),(s,142),(s,h)],
                  [(s,s),(w-s,s),(w-s,106),(s,106)]])
    L['A2'] = (w, [[(0,h),(0,24),(24,0),(w-24,0),(w,24),(w,h+70),(w-s/2,h+110),(w-s,h+70),(w-s,142),(s,142),(s,h)],
                   [(s,s),(w-s,s),(w-s,106),(s,106)]])
    w = 145
    L['N'] = (w, [[(0,h),(0,0),(s/2,-34),(s+6,0),(w-s,h-95),(w-s,0),(w,0),(w,h),(w-s-6,h),(s,95),(s,h)]])
    w = 150
    L['T'] = (w, [[(-12,0),(w+12,0),(w+12,s),(w/2+s/2,s),(w/2+s/2,h),(w/2,h+34),(w/2-s/2,h),(w/2-s/2,s),(-12,s)]])
    w = 125
    L['E'] = (w, [[(0,0),(w+10,0),(w,s),(s,s),(s,102),(w-12,102),(w-22,136),(s,136),(s,h-s),(w,h-s),(w+10,h),(0,h)]])
    w = 140
    L['R'] = (w, [[(0,0),(w-22,0),(w,22),(w,110),(w-26,136),(w,h),(w-s-10,h),(w-s-40,140),(s,140),(s,h),(0,h)],
                  [(s,s),(w-s,s),(w-s,104),(s,104)]])
    return L

L = letters()
word = ['P','L','A','N','T','E','R','A2']
gap = 26
total = sum(L[c][0] for c in word) + gap*(len(word)-1)
x = (W-total)/2
letter_paths = []
centers = []
for c in word:
    w, polys = L[c]
    d = " ".join(poly(p, x, TOP) for p in polys)
    letter_paths.append(d)
    centers.append(x + w/2)
    x += w + gap
LEFT = (W-total)/2; RIGHT = LEFT + total

def bez(p0,p1,p2,p3,t):
    u=1-t
    return (u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],
            u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1])
def bezd(p0,p1,p2,p3,t):
    u=1-t
    return (3*u*u*(p1[0]-p0[0])+6*u*t*(p2[0]-p1[0])+3*t*t*(p3[0]-p2[0]),
            3*u*u*(p1[1]-p0[1])+6*u*t*(p2[1]-p1[1])+3*t*t*(p3[1]-p2[1]))

def vine(segs, width, thorn_every=0.12, leaf_every=0.33, color='#1f5e1c', hi='#4f9a2c'):
    """segs: list of cubic segments. returns svg group."""
    d = "M%.1f,%.1f" % segs[0][0]
    for p0,p1,p2,p3 in segs:
        d += " C%.1f,%.1f %.1f,%.1f %.1f,%.1f" % (*p1,*p2,*p3)
    g = []
    thorns = []; leaves = []
    for (p0,p1,p2,p3) in segs:
        t = random.uniform(0.03, thorn_every)
        side = 1
        while t < 1:
            x,y = bez(p0,p1,p2,p3,t); dx,dy = bezd(p0,p1,p2,p3,t)
            n = math.hypot(dx,dy) or 1; tx,ty = dx/n,dy/n; nx,ny = -ty*side,tx*side
            r = width/2; ln = width*1.25
            b1 = (x-tx*width*0.45+nx*r*0.8, y-ty*width*0.45+ny*r*0.8)
            b2 = (x+tx*width*0.45+nx*r*0.8, y+ty*width*0.45+ny*r*0.8)
            tip = (x+nx*(r+ln)+tx*ln*0.55, y+ny*(r+ln)+ty*ln*0.55)
            thorns.append(f'<path d="M{b1[0]:.1f},{b1[1]:.1f} Q{(b1[0]+tip[0])/2+nx*3:.1f},{(b1[1]+tip[1])/2+ny*3:.1f} {tip[0]:.1f},{tip[1]:.1f} L{b2[0]:.1f},{b2[1]:.1f} Z" fill="#e8dcae" stroke="#120d05" stroke-width="2.5"/>')
            side = -side
            t += thorn_every*random.uniform(0.7,1.3)
        t = random.uniform(0.15, leaf_every)
        lside = 1
        while t < 0.97:
            x,y = bez(p0,p1,p2,p3,t); dx,dy = bezd(p0,p1,p2,p3,t)
            ang = math.degrees(math.atan2(dy,dx)) + (55 if lside>0 else -55) - 90*0
            sc = width/14
            leaves.append(f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang + (-90 if lside>0 else 90):.1f}) scale({sc:.2f})"><use href="#leaf"/></g>')
            lside = -lside
            t += leaf_every*random.uniform(0.8,1.25)
    g.append(f'<path d="{d}" fill="none" stroke="#0a1a08" stroke-width="{width+8}" stroke-linecap="round"/>')
    g += leaves
    g.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>')
    g.append(f'<path d="{d}" fill="none" stroke="{hi}" stroke-width="{width*0.28:.1f}" stroke-linecap="round" transform="translate(-{width*0.12:.1f},-{width*0.18:.1f})" opacity=".8"/>')
    g += thorns
    return "\n".join(g)

T, B = TOP, TOP+LH
cx = W/2
# vine behind: long serpentine across the whole word
back = vine([
    ((LEFT-120, T+40), (LEFT+150, T-160), (LEFT+300, B+150), (LEFT+520, T+120)),
    ((LEFT+520, T+120), (LEFT+700, T-80), (cx+120, B+120), (cx+260, T+90)),
    ((cx+260, T+90), (cx+420, T-60), (RIGHT-80, B+110), (RIGHT+130, T+30)),
], 26)
# vines in front: weaving the other way
front1 = vine([
    ((LEFT-60, B+40), (LEFT+130, B+120), (LEFT+260, T-40), (LEFT+420, T+20)),
    ((LEFT+420, T+20), (LEFT+560, T+70), (LEFT+600, B-10), (cx-60, B+30)),
], 20, thorn_every=0.16)
front2 = vine([
    ((cx+40, T-30), (cx+180, T-120), (cx+300, B-20), (cx+470, B+20)),
    ((cx+470, B+20), (RIGHT-60, B+60), (RIGHT+40, T+60), (RIGHT+90, T-60)),
], 20, thorn_every=0.16)
# hanging tendril down to the bulb
BY = B + 440
tendril = vine([
    ((cx-60, B+30), (cx-140, B+140), (cx+90, B+200), (cx, BY-150)),
], 24, thorn_every=0.2, leaf_every=0.45)
# side tendrils from bulb with hooks
def hook(x0,y0,x1,y1,c1,c2):
    return vine([((x0,y0),c1,c2,(x1,y1))], 14, thorn_every=0.25, leaf_every=2)

hooks = (hook(cx-120, BY+10, cx-420, BY+100, (cx-220,BY-90), (cx-320,BY+170)) + "\n" +
         hook(cx+120, BY+10, cx+420, BY+100, (cx+220,BY-90), (cx+320,BY+170)))

def grabber(x,y,rot):
    return f'''<g transform="translate({x:.1f},{y:.1f}) rotate({rot})">
  <path d="M0,-30 C26,-30 34,-6 30,14 L20,10 L22,30 L8,18 L0,36 L-8,18 L-22,30 L-20,10 L-30,14 C-34,-6 -26,-30 0,-30 Z" fill="#3c7d23" stroke="#0a1a08" stroke-width="5"/>
  <path d="M-14,-16 C-4,-24 8,-24 16,-14" fill="none" stroke="#8fd14f" stroke-width="5" stroke-linecap="round"/>
</g>'''
grabbers = grabber(cx-432, BY+108, 55) + grabber(cx+432, BY+108, -55)

# The bulb (front-facing, mouth open)
spots = []
random.seed(3)
for a, r, rr in [(-140,100,22),(-60,108,17),(-20,78,13),(-100,62,15),(-165,118,14),(-35,118,11),(170,128,13),(10,132,11),(-120,125,10)]:
    sx = cx + r*math.cos(math.radians(a)); sy = BY + r*math.sin(math.radians(a))*0.95
    spots.append(f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{rr}" ry="{rr*0.8:.1f}" fill="#7bc142" stroke="#2c5c14" stroke-width="4"/>')
teeth_top = []; teeth_bot = []
for i in range(9):
    tx = cx - 92 + i*23
    teeth_top.append(f'<path d="M{tx-11},{BY-14} L{tx+11},{BY-14} L{tx},{BY+22 + (6 if i%2 else 0)} Z" fill="#f6f0d6" stroke="#1a0a10" stroke-width="3"/>')
for i in range(8):
    tx = cx - 81 + i*23
    teeth_bot.append(f'<path d="M{tx-11},{BY+78} L{tx+11},{BY+78} L{tx},{BY+44 - (6 if i%2 else 0)} Z" fill="#f6f0d6" stroke="#1a0a10" stroke-width="3"/>')

bulb = f'''
<g>
  <ellipse cx="{cx}" cy="{BY+8}" rx="160" ry="150" fill="#0a1a08"/>
  <ellipse cx="{cx}" cy="{BY}" rx="150" ry="140" fill="url(#bulbGrad)" stroke="#3a0a1c" stroke-width="7"/>
  {''.join(spots)}
  <path d="M{cx-112},{BY-20} C{cx-60},{BY-40} {cx+60},{BY-40} {cx+112},{BY-20} C{cx+120},{BY+40} {cx+80},{BY+92} {cx},{BY+92} C{cx-80},{BY+92} {cx-120},{BY+40} {cx-112},{BY-20} Z" fill="#2a0612" stroke="#1a0208" stroke-width="6"/>
  <path d="M{cx-70},{BY+60} C{cx-30},{BY+30} {cx+30},{BY+30} {cx+70},{BY+60} C{cx+40},{BY+82} {cx-40},{BY+82} {cx-70},{BY+60} Z" fill="#b0234c"/>
  {''.join(teeth_top)}{''.join(teeth_bot)}
  <ellipse cx="{cx-55}" cy="{BY-85}" rx="42" ry="20" fill="#fff" opacity=".35" transform="rotate(-25 {cx-55} {BY-85})"/>
  <!-- petal collar where the stalk attaches -->
  <path d="M{cx-60},{BY-128} L{cx-30},{BY-175} L{cx},{BY-140} L{cx+30},{BY-175} L{cx+60},{BY-128} C{cx+30},{BY-112} {cx-30},{BY-112} {cx-60},{BY-128} Z" fill="#3c7d23" stroke="#0a1a08" stroke-width="5"/>
</g>'''

def arc_text(txt, r, y_center, start_deg, end_deg, size, pid, upper=True):
    # circular text path around bulb
    sx = cx + r*math.cos(math.radians(start_deg)); sy = y_center + r*math.sin(math.radians(start_deg))
    ex = cx + r*math.cos(math.radians(end_deg)); ey = y_center + r*math.sin(math.radians(end_deg))
    sweep = 1 if upper else 0
    return (f'<path id="{pid}" d="M{sx:.1f},{sy:.1f} A{r},{r} 0 0 {sweep} {ex:.1f},{ey:.1f}" fill="none"/>'
            f'<text font-family="Impact, Anton, \'Arial Black\', sans-serif" font-size="{size}" letter-spacing="10" fill="#e8dcae" stroke="#0a1a08" stroke-width="2"><textPath href="#{pid}" startOffset="50%" text-anchor="middle">{txt}</textPath></text>')

GLYPHS = {
 'V': (0.72, [[(0,0),(0.36,1),(0.72,0)]]),
 'U': (0.7, [[(0,0),(0,1),(0.7,1),(0.7,0)]]),
 'L': (0.6, [[(0,0),(0,1),(0.6,1)]]),
 'G': (0.7, [[(0.7,0),(0,0),(0,1),(0.7,1),(0.7,0.5),(0.38,0.5)]]),
 'A': (0.7, [[(0,1.06),(0,0),(0.7,0),(0.7,1.06)],[(0,0.5),(0.7,0.5)]]),
 'R': (0.7, [[(0,1.06),(0,0),(0.7,0),(0.7,0.5),(0,0.5)],[(0.32,0.5),(0.72,1.03)]]),
 'D': (0.7, [[(0,0),(0,1),(0.48,1),(0.7,0.78),(0.7,0.22),(0.48,0),'Z']]),
 'I': (0.0, [[(0,0),(0,1.06)]]),
 'S': (0.7, [[(0.7,0),(0,0),(0,0.5),(0.7,0.5),(0.7,1),(0,1)]]),
 'P': (0.7, [[(0,1.06),(0,0),(0.7,0),(0.7,0.5),(0,0.5)]]),
 'Y': (0.72, [[(0,0),(0.36,0.48),(0.72,0)],[(0.36,0.48),(0.36,1.06)]]),
 'O': (0.7, [[(0,0),(0.7,0),(0.7,1),(0,1),'Z']]),
 'F': (0.62, [[(0.66,0),(0,0),(0,1.06)],[(0,0.5),(0.5,0.5)]]),
 'W': (0.9, [[(0,0),(0.22,1),(0.45,0.38),(0.68,1),(0.9,0)]]),
 'E': (0.66, [[(0.7,0),(0,0),(0,1),(0.7,1)],[(0,0.5),(0.52,0.5)]]),
}
def tagline(txt, size, stroke, R, ycen, color):
    # gentle "smile" arc: circle centred far above; glyphs rotate with the curve
    adv = []
    for ch in txt:
        if ch == ' ': adv.append(size*0.55); continue
        adv.append(GLYPHS[ch][0]*size + stroke + size*0.26)
    tot = sum(adv)
    ccy = ycen - R
    pos = -tot/2
    under, over = [], []
    for ch, a in zip(txt, adv):
        if ch != ' ':
            gw = GLYPHS[ch][0]*size
            mid = pos + (a - size*0.26)/2
            th = mid / R
            gx = cx + R*math.sin(th); gy = ccy + R*math.cos(th)
            d = ""
            for pl in GLYPHS[ch][1]:
                pts = [p for p in pl if p != 'Z']
                d += "M" + " L".join(f"{x*size-gw/2:.1f},{y*size-size:.1f}" for x,y in pts) + (" Z" if 'Z' in pl else "") + " "
            tf = f'translate({gx:.1f},{gy:.1f}) rotate({-math.degrees(th):.2f})'
            under.append(f'<path transform="{tf}" d="{d}"/>')
        pos += a
    body = "".join(under)
    return (f'<g fill="none" stroke="#0a1a08" stroke-width="{stroke+12}" stroke-linejoin="miter" stroke-linecap="square">{body}</g>'
            f'<g fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linejoin="miter" stroke-linecap="square">{body}</g>')

letters_svg = "\n".join(f'<path d="{d}" fill-rule="evenodd"/>' for d in letter_paths)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs>
  <linearGradient id="metal" x1="0" y1="{T-20}" x2="0" y2="{B+110}" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#f4ffd8"/>
    <stop offset=".28" stop-color="#a6e05a"/>
    <stop offset=".47" stop-color="#3f8a1f"/>
    <stop offset=".5" stop-color="#173d0b"/>
    <stop offset=".62" stop-color="#5aa82a"/>
    <stop offset=".85" stop-color="#cbf27c"/>
    <stop offset="1" stop-color="#2f6b16"/>
  </linearGradient>
  <radialGradient id="bulbGrad" cx=".38" cy=".3" r=".8">
    <stop offset="0" stop-color="#ff9cc6"/>
    <stop offset=".55" stop-color="#e5407e"/>
    <stop offset="1" stop-color="#8e1240"/>
  </radialGradient>
  <path id="leaf" d="M0,0 C10,-14 34,-18 52,-4 C36,10 12,10 0,0 Z M4,-1 L44,-5" fill="#3c8a24" stroke="#0a1a08" stroke-width="3"/>
</defs>
<g id="back-vine">{back}</g>
<g id="logo">
  <g fill="#0a1a08" stroke="#0a1a08" stroke-width="26" stroke-linejoin="miter">{letters_svg}</g>
  <g fill="#e8dcae" stroke="#e8dcae" stroke-width="12" stroke-linejoin="miter">{letters_svg}</g>
  <g fill="url(#metal)" stroke="#0a1a08" stroke-width="4" stroke-linejoin="miter">{letters_svg}</g>
</g>
<g id="front-vines">{front1}\n{front2}</g>
<g id="tendril">{tendril}</g>
<g id="hooks">{hooks}{grabbers}</g>
{bulb}
{tagline("VULGAR DISPLAY OF FLOWER", 52, 10, 1900, BY+330, "#e8dcae")}
</svg>'''
open(sys.argv[1], "w").write(svg)
