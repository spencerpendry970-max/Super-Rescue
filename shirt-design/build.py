"""Peace Love & Dubs shirt art. Flat-colour vector, 4500x5400 (15x18in @300dpi)."""
import sys
from art import *
INK,MAG,ORG,YEL,TEAL,VIO,CREAM='#1b0636','#ff1c8e','#ff6412','#ffd40f','#00c4b0','#6b22d6','#fff3d2'
WORD=(sys.argv[1] if len(sys.argv)>1 else 'DUBS').upper()   # DUBS or WUBZ
# row boundaries (y as function of x), sheet-centred coordinates
top=lambda x:-2060+500*np.abs(x/1750)**2.3
b1 =lambda x:-770+150*np.cos(x/1750*math.pi*1.0)
b2 =lambda x: 560+170*np.cos(x/1750*math.pi*1.0+math.pi)
b3 =lambda x: 950+170*np.cos(x/1750*math.pi*1.0+math.pi)
bot=lambda x:2060-470*np.abs(x/1750)**2.3
r1=row('PEACE',[1,.92,1.12,1,.92],top,b1,1590,1770,.017,30)
r2=row('LOVE',[.78,1.42,1.08,.8],b1,b2,1800,1800,.016,32)
r3=row('HANDH',[.5,1,1,1,.5],b2,b3,1780,1760,.026,30)
r4=row(WORD,[1.25,1,1,1] if WORD[0]=='W' else [1,1,1,1],b3,bot,1770,1590,.018,30)
O=r2[1]; cx,cy=O.centroid.x,O.centroid.y
letters=U(r1+r2[:1]+r2[2:]+r3[1:4]+r4+[O]); hearts=U([r3[0],r3[4]])
# eye in the O
def lens(w,h):
    R=(w*w+h*h)/(2*h); return Point(cx,cy+R-h).buffer(R,256)&Point(cx,cy-R+h).buffer(R,256)
E1=lens(500,330); E2=lens(465,296)
c=lambda r:Point(cx,cy).buffer(r,128)
# liquid distortion grows with distance from the lettering
sheet=box(-hw,-hh,hw,hh)
corner=box(hw-T,hh-T,hw,hh)
P=perfs(-hw,-hh,8,9)
# perforations stay out of the lettering so the words read clean
edge=perfs(-hw,-hh,8,9)&(sheet.boundary.buffer(30)|corner.boundary.buffer(30))
base=letters|hearts
solid=base.buffer(150,32).buffer(-110,32)
solid=U([Polygon(g.exterior) for g in getattr(solid,'geoms',[solid])])
holes=(P-solid.buffer(45))|edge
holes=U([h for h in getattr(holes,'geoms',[holes]) if h.area>700])
paper=(sheet-corner)-holes
L=[]; add=lambda g,col:L.append((g,col))
cyc=[MAG,ORG,YEL,TEAL,VIO,INK]
wid=[58,58,58,58,58,34]
ds=[];d=24
for i in range(40):
    ds.append((d+wid[i%6],cyc[i%6])); d+=wid[i%6]
    if d>1500:break
for d,col in reversed(ds):
    g=solid.buffer(d,32).simplify(1.5)
    g=transform(liquid(min(62,d*.16)),segmentize(g,14))
    add(g.buffer(0)&paper,col)
add(solid.buffer(24)&paper,INK)
# letters: two-tone, colour split runs through each row as a rising wave
add(letters,YEL)
def wave(y0,y1,amp,ph,k=190):
    xs=np.linspace(-2100,2100,900)
    return Polygon([(x,y0(x)+amp*math.sin(x/k+ph)) for x in xs]+[(x,y1(x)+60) for x in xs[::-1]])
for rw,a,b,ph,cs in((r1,top,b1,0,(ORG,MAG)),(r2,b1,b2,1.5,(ORG,MAG)),(r4,b3,bot,.8,(ORG,MAG))):
    for frac,col in zip((.55,.79),cs):
        add(U(rw)&wave(lambda x,f=frac:a(x)+f*(b(x)-a(x)),b,*((95,.8,62) if rw is r4 else (46,ph+frac*4))).buffer(0),col)
add(hearts,MAG)
add(E1,INK);add(E2,CREAM)
for r,col in((292,INK),(270,TEAL),(222,VIO),(196,INK)): add(c(r)&E2,col)
add(peace(cx,cy,176,30),YEL)
# torn-off W tab
tab=box(0,0,T,T)-perfs(0,0,1,1)
m=T/2; disc=lambda q:Point(m,m).buffer(q,96)
parts=[(tab,MAG)]
def cone(q,a,n=14):                      # speaker ring (a>0 makes it wavy)
    th=np.linspace(0,2*math.pi,400,endpoint=False)
    return Polygon([(m+(q+a*math.sin(n*t))*math.cos(t),m+(q+a*math.sin(n*t))*math.sin(t)) for t in th])
for q,a,col in((226,0,INK),(208,0,CREAM),(190,0,INK),(168,0,VIO),(150,0,INK),(138,0,TEAL),(122,0,INK),(110,0,TEAL),(94,0,INK),(76,0,YEL)): parts.append((cone(q,a)&tab,col))
parts+=[(Point(m+x,m+y).buffer(17),INK) for x in(-196,196) for y in(-196,196)]
hs=A.scale(A.translate(G['H'],m-50,m-50),.8,.8,origin=(m,m)); parts.append((hs,MAG))
for g,col in parts:
    g=A.rotate(g,17,origin=(T/2,T/2)); add(A.translate(g,hw-T+45,hh-T+185),col)
body=''.join(f'<path fill="{c}" fill-rule="evenodd" d="{path(g.simplify(.6))}"/>\n' for g,c in L if not g.is_empty)
open(f'peace-love-{WORD.lower()}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="4500" height="5400" viewBox="0 0 4500 5400"><title>Peace Love and {WORD.title()}</title><g transform="translate(2210 2560)">\n{body}</g></svg>')
