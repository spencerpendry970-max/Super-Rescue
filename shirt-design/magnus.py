"""Magnus Flow mushroom, redrawn as flat vector from the brand logo (logo pixel coordinates)."""
from art import *
def curve(pts,closed=True,n=14):
    p=np.array(pts,float); N=len(p); o=[]
    g=(lambda i:p[i%N]) if closed else (lambda i:p[min(max(i,0),N-1)])
    for i in range(N if closed else N-1):
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for k in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*b+(c-a)*k+(2*a-5*b+4*c-d)*k*k+(3*b-a-3*c+d)*k**3))
    if not closed:o.append(p[-1])
    return o
blob=lambda *pts:Polygon(curve(pts)).buffer(0)
def trail(pts,w0,w1):
    c=curve(pts,False); t=np.linspace(0,1,len(c)); d=[Point(q).buffer(w0+(w1-w0)*k) for q,k in zip(c,t)]
    return U([U([a,b]).convex_hull for a,b in zip(d,d[1:])])
ell=lambda rx,ry:A.translate(A.scale(Point(0,0).buffer(1,96),rx,ry),480,411)
HAT=Polygon(curve([(322,400),(338,376),(366,350),(388,328),(404,298),(416,262),(428,222),(442,182),(466,150),(498,131),(534,126),(566,133),(589,154),(594,182),(582,204),(562,206),(549,194),(541,182),(531,188),(530,215),(537,250),(554,284),(588,326),(620,366),(638,400)],False)+[(638,411),(322,411)]).buffer(0)
BRIM=ell(164,53)
STEM=Polygon(curve([(453,410),(457,460),(456,510),(446,552),(421,600)],False)+[(424,607),(480,610),(536,607)]+curve([(541,600),(524,552),(515,510),(511,460),(507,410)],False)).buffer(-3).buffer(3)
POI=[(trail([(339,492),(303,512),(280,543),(303,569),(362,574),(440,567),(520,550),(580,533)],7,1.6),(339,492)),
     (trail([(620,516),(655,497),(679,467),(664,446),(628,439),(590,440)],7,3),(620,516))]
BODY=HAT|BRIM|STEM
SILHOUETTE=U([BODY]+[t|Point(c).buffer(19) for t,c in POI])
def draw(K):
    """K maps role -> colour. Returns [(geometry, colour)] back to front."""
    L=[]; ink=K['ink']
    def lay(g,c,clip=None,w=1.6):
        if w: L.append((g.buffer(w) if clip is None else g.buffer(w)&clip,ink))
        L.append((g if clip is None else g&clip,c))
    def poi(i,c):
        t,q=POI[i]; g=t|Point(q).buffer(18); L.append((g.buffer(4),ink)); L.append((g,c)); L.append((Point(q).buffer(11.5),K['white']))
    poi(1,K['poi2'])
    L.append((BODY.buffer(10),ink)); L.append((BODY.buffer(6.5),K['halo'])); L.append((BODY.buffer(1.5),ink))
    H=HAT.buffer(-4)-ell(162,51); a,b,w,d=K['hot'],K['warm'],K['white'],K['deep']
    L.append((H,b))
    lay(blob((436,214),(446,176),(470,144),(505,126),(560,126),(560,150),(520,150),(530,185),(534,212),(485,207)),a,H)
    lay(blob((507,157),(520,144),(552,142),(578,152),(588,176),(580,196),(566,198),(553,184),(538,174),(518,170)),b,H,3)
    lay(blob((563,176),(576,170),(588,180),(578,195),(567,191)),w,H,0)
    lay(blob((446,184),(462,192),(474,199),(455,203),(432,206)),w,H)
    L.append((blob((446,177),(470,186),(492,194),(484,200),(464,195))&H,ink))
    lay(blob((420,226),(450,219),(485,217),(535,226),(537,237),(485,226),(450,228),(418,238)),d,H)
    lay(blob((410,242),(440,237),(475,236),(500,245),(488,258),(488,281),(450,268),(405,267)),a,H)
    L.append((blob((468,233),(500,236),(514,249),(503,260),(483,264),(482,256),(494,247))&H,ink))
    lay(blob((405,270),(448,269),(486,284),(484,291),(446,278),(402,280)),w,H)
    lay(blob((398,318),(412,293),(450,288),(462,300),(440,300),(420,312),(402,334)),a,H,0)
    lay(blob((461,297),(478,295),(503,308),(528,332),(552,372),(485,372),(478,332)),d,H,3)
    lay(blob((492,317),(506,321),(524,345),(534,372),(498,372),(494,340)),w,H,0)
    lay(blob((500,284),(522,292),(558,328),(590,355),(626,366),(636,392),(590,372),(556,348),(530,318)),a,H)
    lay(blob((524,246),(530,262),(536,290),(560,320),(592,350),(560,331),(530,298),(522,272)),w,H,0)
    lay(blob((366,350),(384,333),(415,334),(446,342),(460,372),(392,372)),a,H,2.5)
    lay(blob((360,353),(372,363),(392,370),(372,376),(354,366)),w,H)
    lay(blob((350,362),(362,378),(334,392),(330,384)),d,H)
    for x,y,r in((468,205,10.5),(500,273,15),(414,330,18.5),(542,335,16.5)):
        q=lambda k:A.rotate(A.scale(Point(x,y).buffer(r*k,48),1,.93),-15)
        L+=[(q(1).buffer(3),ink),(q(1),w),(q(.62),a),(q(.27),ink)]
    L.append((BRIM,ink)); L.append((ell(161,50)-ell(151,42.5),b))
    rays=[]
    for i in range(60):
        t=(i+.5)*2*math.pi/60; e=.021
        rays.append(Polygon([(480+48*math.cos(t),411+13*math.sin(t))]+[(480+170*math.cos(t+k),411+50*math.sin(t+k)) for k in(-e*1.3,e*1.3)]))
    L.append((U(rays)&ell(147,39),w))
    L.append((STEM.buffer(1),ink))
    y=np.linspace(0,1,40); X=[0,.25,.5,.75,1]; lo=np.poly1d(np.polyfit(X,[460,463,462,452,430],3)); hi=np.poly1d(np.polyfit(X,[501,505,509,518,534],3))
    from_=lambda u:[(float(lo(v)+(hi(v)-lo(v))*u),417+184*v) for v in y]
    for i,c in enumerate(K['stem']):
        n=len(K['stem']); L.append((Polygon(from_((i+.09)/n)+from_((i+.91)/n)[::-1]).buffer(0),c))
    poi(0,K['poi1'])
    return L
