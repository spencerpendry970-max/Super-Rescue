"""Peace Love & Dubs shirt art. Flat-colour vector, 4500x5400 (15x18in @300dpi)."""
import sys, math, warnings, numpy as np
warnings.filterwarnings('ignore',category=DeprecationWarning)
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, transform
from shapely import affinity as A, segmentize
INK,MAG,ORG,YEL,TEAL,VIO,CREAM='#1b0636','#ff1c8e','#ff6412','#ffd40f','#00c4b0','#6b22d6','#fff3d2'
U=unary_union
WORD=(sys.argv[1] if len(sys.argv)>1 else 'DUBS').upper()   # DUBS or WUBZ
def slit(x0,y0,x1,y1,r0,r1,bend=0):      # tapered, optionally bent, teardrop
    pts=[]
    dx,dy=x1-x0,y1-y0; n=math.hypot(dx,dy)
    for t in np.linspace(0,1,40):
        b=math.sin(t*math.pi)*bend
        pts.append(Point(x0+dx*t-dy/n*b,y0+dy*t+dx/n*b).buffer(r0+(r1-r0)*t**1.6,32))
    return U([U([pts[i],pts[i+1]]).convex_hull for i in range(39)])
def soft(p,r=5): return p.buffer(-r).buffer(2*r).buffer(-r)
C=box(0,0,100,100)
def rnd(tl,tr,br,bl):                    # block with per-corner radii
    p=C
    for (cx,cy,sx,sy,r) in ((0,0,1,1,tl),(100,0,-1,1,tr),(100,100,-1,-1,br),(0,100,1,-1,bl)):
        if r:
            sq=box(*sorted((cx,cx+sx*r))[:1],min(cy,cy+sy*r),max(cx,cx+sx*r),max(cy,cy+sy*r))
            p=p.difference(sq.difference(Point(cx+sx*r,cy+sy*r).buffer(r,64)))
    return p
G={
'P':rnd(8,42,0,8)-slit(44,34,66,34,5,10)-slit(108,84,63,82,17,12,4),
'E':rnd(34,6,6,34)-slit(108,31,46,34,3.5,9,5)-slit(108,69,46,66,3.5,9,-5),
'A':rnd(46,46,6,6)-slit(50,24,50,44,3,9)-slit(50,108,50,76,11,6),
'C':rnd(44,20,20,44)-slit(110,50,47,50,4,14),
'L':rnd(8,0,10,14)-slit(80,-12,72,55,27,17,-4),
'V':(Polygon([(0,0),(100,0),(97,22),(66,100),(34,100),(3,22)]))-slit(50,-8,50,52,13,5),
'D':rnd(6,48,48,6)-slit(47,30,47,70,6,11),
'U':rnd(6,6,46,46)-slit(50,-8,50,64,5,12),
'B':rnd(6,38,42,6)-slit(42,27,64,27,4,8)-slit(42,71,66,71,5,9.5)-slit(108,49,88,49,8,3),
'S':rnd(42,16,42,16)-slit(108,31,42,34,3.5,9,5)-slit(-8,69,58,66,3.5,9,5),
'N':rnd(6,6,6,6)-slit(34,108,34,48,7,5)-slit(66,-8,66,52,7,5),
'W':rnd(6,6,34,34)-slit(33,-8,33,60,5,8)-slit(67,-8,67,60,5,8)-slit(50,108,50,88,6,3),
}
G['Z']=rnd(8,8,8,8)-Polygon([(-9,31),(56,29),(-9,80)]).buffer(3)-Polygon([(109,69),(44,71),(109,20)]).buffer(3)
G={k:soft(v,2.2) for k,v in G.items()}
t=np.linspace(0,2*math.pi,200)
G['H']=A.scale(A.translate(Polygon(list(zip(16*np.sin(t)**3,-(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))))),50,48),2.9,3.1,origin=(50,48))
G['O']=Point(50,50).buffer(50,64)
# row boundaries (y as function of x), sheet-centred coordinates
top=lambda x:-2060+500*np.abs(x/1750)**2.3
b1 =lambda x:-770+150*np.cos(x/1750*math.pi*1.0)
b2 =lambda x: 560+170*np.cos(x/1750*math.pi*1.0+math.pi)
b3 =lambda x: 950+170*np.cos(x/1750*math.pi*1.0+math.pi)
bot=lambda x:2060-470*np.abs(x/1750)**2.3
def row(word,wts,ytop,ybot,wt,wb,gap,vgap):
    tot=sum(wts); g=gap; free=1-g*(len(word)-1); u=0; out=[]
    for ch,w in zip(word,wts):
        w=w/tot*free; u0=u
        def f(x,y,z=None):
            x=np.asarray(x);y=np.asarray(y); v=y/100
            uu=u0+x/100*w
            X=(2*uu-1)*(wt+(wb-wt)*np.sin(v*math.pi/2) if wb>wt else wt+(wb-wt)*(1-np.cos(v*math.pi/2)))
            a=ytop(X)+vgap; b=ybot(X)-vgap
            return X,a+v*(b-a)
        out.append(transform(f,segmentize(G[ch],1.5))); u+=w+g
    return out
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
def peace(x,y,R,w):
    l=[LineString([(x,y-R),(x,y+R)])]+[LineString([(x,y),(x+s*R*.707,y+R*.707)]) for s in(-1,1)]
    d=Point(x,y).buffer(R,128)
    return (d-Point(x,y).buffer(R-w,128))|(U([q.buffer(w/2) for q in l])&d)
# liquid distortion grows with distance from the lettering
def liquid(k):
    def f(x,y,z=None):
        x=np.asarray(x);y=np.asarray(y)
        return (x+k*(np.sin(y/210+.6)+.6*np.sin(y/97+x/340)), y+k*(np.sin(x/235)+.6*np.sin(x/118-y/300)))
    return f
T=520; hw,hh=4*T,4.5*T
sheet=box(-hw,-hh,hw,hh)
corner=box(hw-T,hh-T,hw,hh)
def perfs(x0,y0,nx,ny,r=17,n=10):
    o=[]
    for i in range(nx+1):
        for j in range(ny*n+1): o.append(Point(x0+i*T,y0+j*T/n).buffer(r,12))
    for j in range(ny+1):
        for i in range(nx*n+1): o.append(Point(x0+i*T/n,y0+j*T).buffer(r,12))
    return U(o)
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
def path(g):
    o=[]
    for p in getattr(g,'geoms',[g]):
        if p.geom_type!='Polygon':continue
        for r in [p.exterior,*p.interiors]:
            o.append('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in list(r.coords)[:-1])+'Z')
    return ''.join(o)
body=''.join(f'<path fill="{c}" fill-rule="evenodd" d="{path(g.simplify(.6))}"/>\n' for g,c in L if not g.is_empty)
open(f'peace-love-{WORD.lower()}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="4500" height="5400" viewBox="0 0 4500 5400"><title>Peace Love and {WORD.title()}</title><g transform="translate(2210 2560)">\n{body}</g></svg>')
