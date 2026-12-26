"""Colorado flag edition. 4500x5400 (15x18in @300dpi), flat colours."""
import sys
from art import *
WORD=(sys.argv[1] if len(sys.argv)>1 else 'WUBZ').upper()
# Colorado flag colours only: blue, white, red, gold + navy linework
INK,BLUE,WHITE,RED,GOLD='#07123a','#0b3d9c','#ffffff','#c8102e','#ffd100'
sheet=box(-hw,-hh,hw,hh)
q=lambda x:np.abs(x/1750)**2.3
top=lambda x:-2150+430*q(x)
b1 =lambda x:-1175+110*q(x)
l0 =lambda x:-960+0*x
l1 =lambda x:235+0*x
a0 =lambda x:965+170*q(x)
a1 =lambda x:1180+170*q(x)
b3 =lambda x:1200+150*q(x)
bot=lambda x:2120-430*q(x)
r1=row('PEACE',[1,.92,1.12,1,.92],top,b1,1600,1780,.017,20)
# LOVE: the O is the Colorado C
cx,cy,R=-385,-345,770
def place(ch,x0,x1): return A.translate(A.scale(segmentize(G[ch],1),(x1-x0)/100,(l1(0)-l0(0))/100,origin=(0,0)),x0,l0(0))
L_=place('L',-1830,-1235); V_=place('V',465,1165); E_=place('E',1235,1830)
c=lambda r:Point(cx,cy).buffer(r,128)
wedge=Polygon([(cx,cy),(cx+1400,cy-800),(cx+1400,cy+800)])
Cee=(c(R)-c(R*.53)-wedge).buffer(-8).buffer(8); disc=c(R*.485)
r2=[L_,V_,E_]
r3=row('AND',[1,1,1],a0,a1,640,640,.03,8)
r4=row(WORD,[1.25,1,1,1] if WORD[0]=='W' else [1]*4,b3,bot,1780,1590,.018,20)
def mass(g,d=150,e=-105):
    g=U(g).buffer(d,32).buffer(e,32); return U([Polygon(p.exterior) for p in getattr(g,'geoms',[g])])
M1,M2,M4=mass(r1),mass(r2+[Cee,disc],50,-5),mass(r3+r4)
# flow mushroom, bottom-right corner (drawn around 0,0 = middle of the cap rim)
def spin(g): return A.translate(A.scale(A.rotate(g,9,origin=(0,0)),.86,.86,origin=(0,0)),1752,2110)
th=np.linspace(math.pi,2*math.pi,120)
cap=Polygon([(425*math.cos(t),-345*abs(math.sin(t))**.8) for t in th]+[(425*math.cos(t),62*math.sin(t)) for t in np.linspace(0,math.pi,80)]).buffer(-14).buffer(14)
under=A.scale(Point(0,0).buffer(1,64),372,58); under=A.translate(under,0,18)
sy=np.linspace(0,1,60)
sw=lambda v:78+22*np.cos(v*math.pi*1.1)+75*v**3
sx=lambda v:-34*np.sin(v*math.pi)
stem=Polygon([(sx(v)-sw(v),20+v*400) for v in sy]+[(sx(v)+sw(v),20+v*400) for v in sy[::-1]]).buffer(-20).buffer(20)
shroom=spin(cap|stem)
P=perfs(-hw,-hh,8,9); edge=P&sheet.boundary.buffer(30)
holes=(P-(M1|M2|M4|shroom.buffer(30)).buffer(40))|(edge-shroom.buffer(50))
holes=U([h for h in holes.geoms if h.area>700]); paper=sheet-holes
L=[]
def add(g,col,clip=paper): L.append((g&clip,col))
def echo(m,cols,ws,n,clip,k=.16):
    ds=[];d=20
    for i in range(n): d+=ws[i%len(ws)]; ds.append((d,cols[i%len(cols)]))
    for d,col in reversed(ds):
        g=transform(liquid(min(60,d*k)),segmentize(m.buffer(d,32).simplify(1.5),14)); add(g.buffer(0),col,clip)
# flag stripes
xs=np.linspace(-2300,2300,500)
below=lambda f:Polygon([(x,f(x)) for x in xs]+[(2300,2600),(-2300,2600)])
s1=lambda x:-1010+28*math.sin(x/260)+14*math.sin(x/121+1)
white=below(s1)&paper; blue=paper-white
add(sheet,BLUE); echo(M1,[BLUE,INK],[78,20],14,blue)
add(sheet,WHITE,white); echo(M2,[WHITE,GOLD],[70,18],14,white)
# mountain ranges
rng=np.random.default_rng(1876)          # Colorado statehood
def ridge(peaks,amp):
    pts=[peaks[0]]
    for (x0,y0),(x1,y1) in zip(peaks,peaks[1:]):
        n=max(3,int(abs(x1-x0)/75))
        for i in range(1,n):
            f=i/n; pts.append((x0+(x1-x0)*f+rng.uniform(-14,14),y0+(y1-y0)*f+rng.uniform(-amp,amp)))
        pts.append((x1,y1))
    return pts
hill=lambda pts:Polygon(pts+[(2400,2600),(-2400,2600)]).buffer(0)
def rangeof(peaks,amp,cols,w,snow,tops):
    pts=ridge(peaks,amp); m=hill(pts)
    add(A.translate(m,0,0).buffer(20,join_style=2),INK); add(m,cols[0])
    for i in range(1,16):
        k=min(34,i*7); g=A.translate(m.buffer(-2*i),0,i*w)
        add(transform(liquid(k),segmentize(g,16)).buffer(0)&m,cols[i%len(cols)])
    for (px,py) in tops:                  # snow caps with a shaded lee side
        z=[(px-460,py-60),(px+460,py-60)]; n=10
        zz=[(px+460-920*i/n, py+snow*(1.0 if i%2 else .55)+30*math.sin(px+i*2)) for i in range(n+1)]
        cap=Polygon(z+zz).buffer(0)&m
        cap=U([p for p in getattr(cap,'geoms',[cap]) if p.distance(Point(px,py+20))<30])
        add(cap.buffer(13)&m,INK); add(cap,WHITE)
        lee=Polygon([(px,py-80),(px+20,py+snow*.3),(px-30,py+snow*.5),(px+45,py+snow*1.2),(px+600,py+snow*1.2),(px+600,py-80)])
        add(cap&lee&U([LineString([(px-900+k*34,py-300),(px-1500+k*34,py+700)]).buffer(6) for k in range(60)]),BLUE)
far=[(-2300,640),(-1960,330),(-1640,560),(-1150,240),(-800,600),(-420,430),(0,620),(330,300),(620,540),(1190,150),(1560,520),(1900,290),(2300,600)]
mid=[(-2300,520),(-2020,650),(-1560,425),(-1200,760),(-760,480),(-300,800),(330+430,360),(1160,740),(1580,470),(1950,760),(2300,640)]
rangeof(far,20,[BLUE,WHITE],44,150,[far[1],far[3],far[7],far[9],far[11]])
rangeof(mid,18,[RED,GOLD],52,200,[mid[2],mid[4],mid[6],mid[8]])
fore=lambda x:905+190*q(x)+22*math.sin(x/170)
F=below(fore)
def pine(x,h):
    y=fore(x)+25; o=[box(x-h*.045,y-h*.2,x+h*.045,y+20)]
    for i in range(4):
        w=h*(.17+.085*i); t=y-h+h*.19*i; o.append(Polygon([(x,t),(x+w,t+h*.33),(x,t+h*.27),(x-w,t+h*.33)]))
    return U(o)
tx=[-2030,-1900,-1770,-1650,-1515,-1400,-1270,-1130,-1010,-890,890,1000,1125,1260,1390,1500,1640,1760,1890,2020]
trees=U([pine(x,h) for x,h in zip(tx,rng.uniform(190,330,len(tx)))])
add(F.buffer(20)|trees,INK); add(F,BLUE); echo(M4,[BLUE,INK],[78,20],14,paper&F)
# lettering
for m in(M1,M2,M4): add(m.buffer(20),INK)
def wave(f,amp,ph,k): 
    x=np.linspace(-2100,2100,900); return Polygon([(a,f(a)+amp*math.sin(a/k+ph)) for a in x]+[(2100,2700),(-2100,2700)])
def fill(g,a,b,cols,amp,ph,k):
    g=U(g); add(g,cols[0])
    for f,col in zip((.55,.79),cols[1:]): add(g&wave(lambda x,f=f:a(x)+f*(b(x)-a(x)),amp,ph(f),k),col)
fill(r1,top,b1,(WHITE,GOLD,RED),46,lambda f:f*4,190)
fill(r2,l0,l1,(GOLD,RED,BLUE),46,lambda f:1.5+f*4,190)
fill(r4,b3,bot,(WHITE,GOLD,RED),95,lambda f:.8,62)
add(U(r3),WHITE)
add(Cee,RED); add(disc,GOLD)
def lens(w,h):
    r=(w*w+h*h)/(2*h); return Point(cx,cy+r-h).buffer(r,256)&Point(cx,cy-r+h).buffer(r,256)
E2=lens(322,205); add(E2.buffer(20),INK); add(E2,WHITE)
for r,col in((200,INK),(184,BLUE),(150,WHITE),(134,INK)): add(c(r)&E2,col)
add(peace(cx,cy,118,21),GOLD)
ALL=box(-3000,-3000,3000,3000)
def ribbon(pts,w):                       # tapered flow line
    pts=np.array(pts,float); t=np.linspace(0,1,len(pts)); f=np.linspace(0,1,90)
    # Catmull-Rom through the points
    p=np.vstack([2*pts[0]-pts[1],pts,2*pts[-1]-pts[-2]]); out=[]
    for u in f*(len(pts)-1):
        i=min(int(u),len(pts)-2); k=u-i; a,b,c_,d=p[i:i+4]
        out.append(.5*(2*b+(c_-a)*k+(2*a-5*b+4*c_-d)*k*k+(3*b-a-3*c_+d)*k**3))
    ds=[Point(o).buffer(max(3,w*(1-g**1.5)),16) for o,g in zip(out,f)]
    return U([U([a,b]).convex_hull for a,b in zip(ds,ds[1:])])
free=paper-M4.buffer(34)
flow=[(ribbon([(1700,2230),(1330,2200),(1000,2262),(640,2238),(250,2290),(-120,2272)],27),GOLD),
      (ribbon([(1700,2290),(1360,2262),(1040,2312),(700,2290),(380,2318)],22),RED),
      (ribbon([(1700,2160),(1390,2128),(1130,2200),(850,2196),(600,2215)],20),WHITE)]
for g,k in flow: add(g.buffer(15),INK,free)
for g,k in flow: add(g,k,free-U([]))
add(shroom.buffer(46),INK,ALL); add(shroom.buffer(28),WHITE,ALL); add(shroom.buffer(14),INK,ALL)
add(spin(stem),WHITE,ALL)
add(spin(cap),RED,ALL)
def arm(a0,width,ox=-40,oy=-165):        # spiral streamlines across the cap
    R_=np.linspace(26,640,140); f=lambda s_:[(ox+q_*1.25*math.cos(a0+s_*width+q_/118),oy+q_*.8*math.sin(a0+s_*width+q_/118)) for q_ in R_]
    return Polygon(f(-1)+f(1)[::-1]).buffer(0)
top_=cap-under.buffer(20)
for i in range(5):
    a=i*2*math.pi/5; add(spin(arm(a,.30)&top_),INK,ALL); add(spin(arm(a,.23)&top_),(GOLD,WHITE,GOLD,WHITE,GOLD)[i],ALL)
add(spin(A.translate(A.scale(Point(0,0).buffer(1,48),52,40),-40,-165)),INK,ALL); add(spin(A.translate(A.scale(Point(0,0).buffer(1,48),38,28),-40,-165)),GOLD,ALL)
add(spin(under.buffer(12)),INK,ALL)
gills=U([Polygon([(0,-60),(x-9,90),(x+9,90)]) if abs(x)<1 else Polygon([(x*.45,-60),(x-8,90),(x+8,90)]) for x in range(-420,421,42)])
add(spin(gills&under.buffer(-4)-stem.buffer(12)),GOLD,ALL)
add(spin(stem&box(-300,20,300,110)),WHITE,ALL)
for o,w in((-.55,9),(-.1,12),(.4,9)):    # flow lines up the stem
    l=LineString([(sx(v)+o*sw(v)+12*math.sin(v*9),20+v*400) for v in sy]).buffer(w); add(spin(l&stem),BLUE,ALL)
body=''.join(f'<path fill="{k}" fill-rule="evenodd" d="{path(g.simplify(.6))}"/>\n' for g,k in L if not g.is_empty)
open(f'peace-love-{WORD.lower()}-colorado.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="4500" height="5400" viewBox="0 0 4500 5400"><title>Peace Love and {WORD.title()} - Colorado</title><g transform="translate(2250 2700)">\n{body}</g></svg>')
