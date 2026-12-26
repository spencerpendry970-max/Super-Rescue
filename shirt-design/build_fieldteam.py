"""Psychedelic Field Team patch. 4500x5400 (15x18in @300dpi), 7 flat colours."""
from art import *
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
INK,MAG,ORG,YEL,TEAL,VIO,CREAM='#1b0636','#ff1c8e','#ff6412','#ffd40f','#00c4b0','#6b22d6','#fff3d2'
# ---- type: National Park (OFL), outlined
F=TTFont('fonts/national-park-latin-800-normal.woff2'); GS=F.getGlyphSet(); CM=F.getBestCmap(); CAP=F['OS/2'].sCapHeight
def glyph(ch):
    pen=DecomposingRecordingPen(GS); GS[CM[ord(ch)]].draw(pen); cs=[]; c=[]
    def close():
        nonlocal c
        if len(c)>2: cs.append(Polygon(c))
        c=[]
    for op,a in pen.value:
        if op=='moveTo': close(); c=[a[0]]
        elif op=='lineTo': c.append(a[0])
        elif op=='qCurveTo':
            q=list(a); p0=c[-1]
            for i in range(len(q)-1):
                e=q[i+1] if i==len(q)-2 else ((q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2)
                c+=[tuple((1-t)**2*p0[k]+2*t*(1-t)*q[i][k]+t*t*e[k] for k in(0,1)) for t in np.linspace(0,1,13)[1:]]; p0=e
        elif op=='curveTo':
            p0=c[-1]; c+=[tuple((1-t)**3*p0[k]+3*t*(1-t)**2*a[0][k]+3*t*t*(1-t)*a[1][k]+t**3*a[2][k] for k in(0,1)) for t in np.linspace(0,1,17)[1:]]
        else: close()
    close()
    if not cs: return Polygon(),GS[CM[ord(ch)]].width
    ccw=lambda p:p.exterior.is_ccw                 # nonzero fill: strokes overlap, counters run the other way
    main=ccw(max(cs,key=lambda p:p.area)); g=U([p.buffer(0) for p in cs if ccw(p)==main])-U([p.buffer(0) for p in cs if ccw(p)!=main])
    return g,GS[CM[ord(ch)]].width
def arc(txt,cx,cy,r,cap,sweep,bottom=False):   # r = baseline radius; fills `sweep` degrees
    s=cap/CAP; gl=[glyph(ch) for ch in txt]; W_=sum(w for _,w in gl)*s
    rad=r+(-cap/2 if bottom else cap/2); track=(math.radians(sweep)*rad-W_)/(len(txt)-1); x=-(W_+track*(len(txt)-1))/2; o=[]
    for g,w in gl:
        a=(x+w*s/2)/rad
        if not g.is_empty:
            h=A.translate(A.scale(g,s,-s,origin=(0,0)),-w*s/2,r if bottom else -r)
            o.append(A.translate(A.rotate(h,math.degrees(-a if bottom else a),origin=(0,0)),cx,cy))
        x+=w*s+track
    return U(o),track
# ---- extra groovy letters for the ribbon
G['I']=soft(rnd(14,14,14,14),2)
G['T']=soft(rnd(20,20,0,0)-Polygon([(-9,36),(24,36),(33,109),(-9,109)]).buffer(4)-Polygon([(109,36),(76,36),(67,109),(109,109)]).buffer(4),2)
G['R']=soft(rnd(8,42,8,8)-slit(44,30,64,30,5,9)-slit(48,108,48,78,10,5)-slit(110,58,92,56,7,3),2)
G['G']=soft(rnd(44,24,20,44)-slit(110,34,50,46,5,14,4)-slit(62,70,46,60,7,9),2)
G['_']=box(0,0,100,100)
L=[]
def add(g,c,clip=None): L.append((g if clip is None else g&clip,c))
CX,CY=0,-430; circ=lambda r,x=CX,y=CY:Point(x,y).buffer(r,256)
# ---- patch rim and ring
for r,c in((2110,INK),(2072,MAG),(2020,ORG),(1968,YEL),(1916,TEAL),(1864,INK)): add(circ(r),c)
top_,k1=arc('PSYCHEDELIC FIELD TEAM',CX,CY,1478,250,177)
bot_,k2=arc('RESEARCH COORDINATOR',CX,CY,1728,225,159,True)
print('tracking',round(k1),round(k2))
add(top_,YEL); add(bot_,CREAM)
def star(x,y,r): return Polygon([(x+(r if i%2==0 else r*.42)*math.sin(i*math.pi/5),y-(r if i%2==0 else r*.42)*math.cos(i*math.pi/5)) for i in range(10)])
for s_ in(-1,1):
    t=math.radians(94.5); add(star(CX+s_*1602*math.sin(t),CY-1602*math.cos(t),82),MAG)
# ---- the ordinary world: two-tone field-guide landscape
IN=circ(1362); add(circ(1390),CREAM); add(IN,CREAM)
xs=np.linspace(-1500,1500,400)
under=lambda f:Polygon([(x,f(x)) for x in xs]+[(1500,1500),(-1500,1500)])
rng=np.random.default_rng(1943)
def peaks(P):
    o=[P[0]]
    for a,b in zip(P,P[1:]):
        n=max(3,int((b[0]-a[0])/70)); o+=[(a[0]+(b[0]-a[0])*i/n+rng.uniform(-10,10),a[1]+(b[1]-a[1])*i/n+rng.uniform(-16,16)) for i in range(1,n)]+[b]
    return Polygon(o+[(1500,1500),(-1500,1500)]).buffer(0)
for i in range(7): add(LineString([(-1500,-1500+i*105),(1500,-1500+i*105)]).buffer(5),TEAL,IN)
rg=peaks([(-1500,-330),(-1130,-760),(-820,-420),(-560,-620),(0,-300),(480,-560),(760,-380),(1080,-800),(1500,-300)])
add(rg.buffer(16),INK,IN); add(rg,TEAL,IN)
for px,py in((-1130,-760),(-560,-620),(480,-560),(1080,-800)):
    z=[(px+300-60*i,py+(190 if i%2 else 105)) for i in range(11)]; cap=Polygon([(px-300,py-60),(px+300,py-60)]+z).buffer(0)&rg
    add(cap,CREAM,IN)
ground=lambda x:120+40*math.sin(x/330)
def pine(x,h):
    y=ground(x)+20; o=[box(x-h*.045,y-h*.2,x+h*.045,y+20)]
    for i in range(4):
        w=h*(.17+.085*i); t=y-h+h*.19*i; o.append(Polygon([(x,t),(x+w,t+h*.33),(x,t+h*.27),(x-w,t+h*.33)]))
    return U(o)
add(U([pine(x,h) for x,h in zip(range(-1330,1400,125),rng.uniform(260,430,30))]),INK,IN)
gd=under(ground); add(gd.buffer(14),INK,IN); add(gd,CREAM,IN)
for i in range(1,9): add(A.translate(LineString([(x,ground(x)) for x in xs]),0,i*105).buffer(5),TEAL,IN)
# ---- magnifying glass; the lens shows what is really going on
lx,ly,R=-150,-560,730
def turn(g): return A.rotate(g,-42,origin=(lx,ly))
handle=turn(box(lx-105,ly+R+150,lx+105,ly+R+730).buffer(-60).buffer(60)); neck=turn(box(lx-58,ly+R,lx+58,ly+R+190))
ferr=turn(box(lx-125,ly+R+150,lx+125,ly+R+235).buffer(-20).buffer(20)); shine=turn(box(lx-62,ly+R+300,lx-28,ly+R+640).buffer(-15).buffer(15))
keep=circ(1864)
for g in(neck,handle,ferr): add(g.buffer(30),INK)
add(neck,YEL); add(handle,ORG); add(ferr,YEL); add(shine,CREAM)
add(circ(R+118,lx,ly),INK); add(circ(R+88,lx,ly),YEL); add(circ(R+30,lx,ly),INK); LENS=circ(R,lx,ly)
# mushroom, magnified
mx,my=lx,ly+80
th=np.linspace(math.pi,2*math.pi,120)
cap=Polygon([(mx+500*math.cos(t),my-440*abs(math.sin(t))**.8) for t in th]+[(mx+500*math.cos(t),my+72*math.sin(t)) for t in np.linspace(0,math.pi,80)]).buffer(-18).buffer(18)
v=np.linspace(0,1,60); sw=100+25*np.cos(v*math.pi)+110*v**3; sx=mx-40*np.sin(v*math.pi)
stem=Polygon([(a-b,my+20+c*760) for a,b,c in zip(sx,sw,v)]+[(a+b,my+20+c*760) for a,b,c in zip(sx[::-1],sw[::-1],v[::-1])])
body=cap|stem
cols=[MAG,ORG,YEL,TEAL,VIO]; ds=[30+62*(i+1) for i in range(16)]
add(LENS,VIO)
for i,d in reversed(list(enumerate(ds))): add(transform(liquid(min(48,d*.16)),segmentize(body.buffer(d,32).simplify(1.5),14)).buffer(0),cols[i%5],LENS)
add(body.buffer(30),INK,LENS); add(stem,CREAM,LENS)
for o_,w,c in((-.62,20,VIO),(-.2,20,TEAL),(.22,20,MAG),(.62,20,ORG)):
    add(LineString([(a+o_*b+14*math.sin(k*9),my+20+k*760) for a,b,k in zip(sx,sw,v)]).buffer(w)&stem,c,LENS)
und=A.translate(A.scale(Point(0,0).buffer(1,64),440,66),mx,my+18)
add(cap,MAG)
ex,ey=mx,my-200
for i in range(8):                            # flames of colour spiralling out of the eye
    a0=i*math.pi/4; r_=np.linspace(60,760,140); f=lambda s_:[(ex+q*1.2*math.cos(a0+s_*.2+q/210),ey+q*.85*math.sin(a0+s_*.2+q/210)) for q in r_]
    g=Polygon(f(-1)+f(1)[::-1]).buffer(0)&(cap-und.buffer(24)); add(g.buffer(9)&(cap-und.buffer(24)),INK); add(g,[YEL,ORG][i%2])
def lens(w,h):
    q=(w*w+h*h)/(2*h); return Point(ex,ey+q-h).buffer(q,256)&Point(ex,ey-q+h).buffer(q,256)
E2=lens(270,158); add(E2.buffer(24),INK); add(E2,CREAM); e=lambda r:circ(r,ex,ey)
for r,c in((150,INK),(134,TEAL),(104,VIO),(78,INK)): add(e(r)&E2,c)
add(circ(24,ex-30,ey-34),CREAM)
add(und.buffer(14),INK)
rays=U([Polygon([(mx,my-70),(mx+500*math.cos(t-.02),my+18+75*math.sin(t-.02)),(mx+500*math.cos(t+.02),my+18+75*math.sin(t+.02))]) if False else Polygon([(mx+90*math.cos(t),my+18+13*math.sin(t)),(mx+500*math.cos(t-.026),my+18+75*math.sin(t-.026)),(mx+500*math.cos(t+.026),my+18+75*math.sin(t+.026))]) for t in np.linspace(0,2*math.pi,48,endpoint=False)])
add(rays&und,YEL); add((stem&box(mx-300,my+18,mx+300,my+110)),CREAM)
gl=circ(R-60,lx,ly)-circ(R-95,lx,ly); w1=Polygon([(lx,ly)]+[(lx+1200*math.cos(math.radians(t)),ly+1200*math.sin(math.radians(t))) for t in range(200,238,2)]); w2=Polygon([(lx,ly)]+[(lx+1200*math.cos(math.radians(t)),ly+1200*math.sin(math.radians(t))) for t in range(242,249)])
add(gl&(w1|w2),CREAM)
# ---- ribbon: IN TRAINING
rt=lambda x:1545-0*x+170*np.cos(np.asarray(x)/2000*math.pi/1.0)*.55; rb=lambda x:rt(x)+640
X=np.linspace(-1850,1850,200)
rib=Polygon([(x,float(rt(x))) for x in X]+[(x,float(rb(x))) for x in X[::-1]])
for s_ in(-1,1):
    y0=float(rt(1850)); tail=Polygon([(s_*1600,y0+190),(s_*2170,y0+150),(s_*2010,y0+480),(s_*2170,y0+790),(s_*1600,y0+800)])
    add(tail.buffer(30,join_style=2),INK); add(tail,VIO); fold=Polygon([(s_*1600,y0+800),(s_*1850,y0+640),(s_*1600,y0+640)]); add(fold.buffer(12),INK)
add(rib.buffer(32),INK); add(rib,MAG)
r_=row('IN_TRAINING',[.5,1,.32,1,1,1.05,.5,1,.5,1,1.05],rt,rb,1700,1700,.011,88); r_.pop(2); w_=U(r_)
add(w_.buffer(26),INK); add(w_,YEL)
wv=Polygon([(x,float(rt(x))+400+34*math.sin(x/95)) for x in np.linspace(-1900,1900,700)]+[(1900,2600),(-1900,2600)]); add(w_&wv,ORG)
svg=''.join(f'<path fill="{c}" fill-rule="evenodd" d="{path(g.simplify(.6))}"/>\n' for g,c in L if not g.is_empty)
open('psychedelic-field-team.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="4500" height="5400" viewBox="0 0 4500 5400"><title>Psychedelic Field Team Research Coordinator, In Training</title><g transform="translate(2250 2745) scale(.965)">\n{svg}</g></svg>')
