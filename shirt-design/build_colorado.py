"""Colorado flag edition. 4500x5400 (15x18in @300dpi), flat colours."""
import sys
from art import *
WORD=(sys.argv[1] if len(sys.argv)>1 else 'WUBZ').upper()
# Colorado flag colours only: blue, white, red, gold + navy linework
INK,BLUE,WHITE,RED,GOLD='#07123a','#0b3d9c','#ffffff','#c8102e','#ffd100'
sheet=box(-hw,-hh,hw,hh); corner=box(hw-T,hh-T,hw,hh)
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
P=perfs(-hw,-hh,8,9); edge=P&(sheet.boundary.buffer(30)|corner.boundary.buffer(30))
holes=(P-(M1|M2|M4).buffer(40))|edge
holes=U([h for h in holes.geoms if h.area>700]); paper=(sheet-corner)-holes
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
# torn speaker tab
m=T/2; tab=box(0,0,T,T)-perfs(0,0,1,1); d=lambda r:Point(m,m).buffer(r,96)
parts=[(tab,RED)]+[(d(r),k) for r,k in((226,INK),(208,WHITE),(190,INK),(168,BLUE),(146,WHITE),(134,BLUE),(114,INK),(84,GOLD))]
parts+=[(Point(m+x,m+y).buffer(17),INK) for x in(-196,196) for y in(-196,196)]
parts.append((A.scale(A.translate(G['H'],m-50,m-50),.85,.85,origin=(m,m)),RED))
for g,k in parts: add(A.translate(A.rotate(g,17,origin=(m,m)),hw-T+45,hh-T+185),k,box(-3000,-3000,3000,3000))
body=''.join(f'<path fill="{k}" fill-rule="evenodd" d="{path(g.simplify(.6))}"/>\n' for g,k in L if not g.is_empty)
open(f'peace-love-{WORD.lower()}-colorado.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="4500" height="5400" viewBox="0 0 4500 5400"><title>Peace Love and {WORD.title()} - Colorado</title><g transform="translate(2210 2560)">\n{body}</g></svg>')
