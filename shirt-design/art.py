"""Shared shapes for the shirt art: hand-built letters, warps, perforations."""
import math, warnings, numpy as np
warnings.filterwarnings("ignore",category=DeprecationWarning)
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, transform
from shapely import affinity as A, segmentize
U=unary_union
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
def peace(x,y,R,w):
    l=[LineString([(x,y-R),(x,y+R)])]+[LineString([(x,y),(x+s*R*.707,y+R*.707)]) for s in(-1,1)]
    d=Point(x,y).buffer(R,128)
    return (d-Point(x,y).buffer(R-w,128))|(U([q.buffer(w/2) for q in l])&d)
def liquid(k):
    def f(x,y,z=None):
        x=np.asarray(x);y=np.asarray(y)
        return (x+k*(np.sin(y/210+.6)+.6*np.sin(y/97+x/340)), y+k*(np.sin(x/235)+.6*np.sin(x/118-y/300)))
    return f
T=520; hw,hh=4*T,4.5*T
def perfs(x0,y0,nx,ny,r=17,n=10):
    o=[]
    for i in range(nx+1):
        for j in range(ny*n+1): o.append(Point(x0+i*T,y0+j*T/n).buffer(r,12))
    for j in range(ny+1):
        for i in range(nx*n+1): o.append(Point(x0+i*T/n,y0+j*T).buffer(r,12))
    return U(o)
def path(g):
    o=[]
    for p in getattr(g,'geoms',[g]):
        if p.geom_type!='Polygon':continue
        for r in [p.exterior,*p.interiors]:
            o.append('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in list(r.coords)[:-1])+'Z')
    return ''.join(o)
