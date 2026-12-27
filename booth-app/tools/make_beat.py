"""Original 5.0 s, 120 BPM backing beat, cut to match timeline.js. Usage: make_beat.py out.aac (needs numpy + ffmpeg)"""
import sys, subprocess, numpy as np
R=44100; N=int(5.0*R); L=np.zeros(N+R*2); rng=np.random.default_rng(7)
def add(t,s,g=1.):
    i=int(t*R); n=min(len(s),len(L)-i); L[i:i+n]+=s[:n]*g
def T(d): return np.arange(int(d*R))/R
def kick(d=.35): t=T(d); return np.sin(2*np.pi*(48*t+95*(1-np.exp(-t*28))/28))*np.exp(-t*9)
def clap(): t=T(.22); return np.diff(rng.normal(size=len(t)+1))*np.exp(-t*24)*.5
def hat(d=.05): t=T(d); return np.diff(rng.normal(size=len(t)+1))*np.exp(-t*80)*.35
def lp(x,fc):                       # one-pole low pass, time-varying cutoff
    a=1-np.exp(-2*np.pi*np.broadcast_to(fc,x.shape)/R); y=np.empty_like(x); s=0.
    for i in range(len(x)): s+=a[i]*(x[i]-s); y[i]=s
    return y
def saw(f,d): t=T(d); return sum(2*((f*k*t+p)%1)-1 for k,p in ((1,0),(1.007,.3),(.994,.6)))/3
def pluck(f,d=.22): t=T(d); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)+.2*np.sin(6*np.pi*f*t))*np.exp(-t*13)
A=55.; st=lambda n:A*2**(n/12)
def beat(t,notes):                  # one half-time or 4/4 beat of arp
    for i,n in enumerate(notes): add(t+i*.125,pluck(st(n+36)),.20)
for b in (0,.5): add(b,kick(),.9); beat(b,(0,7,12,15))
for i in range(8): add(i*.125,hat(),.5)
t=T(1.0); add(0,lp(rng.normal(size=len(t)),200+7000*t**2)*t**2,.55)           # riser
t=T(2.0); w=lp(saw(st(0),2.0),250+1500*(.5+.5*np.sin(2*np.pi*3*t-1.5))**2); add(1.0,w*np.minimum(1,(2-t)*20),.75)
add(1.0,np.sin(2*np.pi*41*T(1.2))*np.exp(-T(1.2)*2.5),.9); add(1.0,kick(.5),1.1); add(2.0,clap(),1.2); add(2.0,kick(),.8)
for i,n in enumerate((15,12,7,12,19,15,12,7)): add(1.0+i*.25,pluck(st(n+36),.5),.16)
for i in range(8): add(3.0+i*.0625,clap(),.35+.08*i)                             # rewind roll
t=T(.5); add(3.0,np.sin(2*np.pi*(900*t-800*t**2))*.5*(1-t*2),.35)
for b in (3.5,4.0): add(b,kick(),1.05); add(b+.25,clap(),.6); beat(b,(0,12,7,15)); add(b,lp(saw(st(3 if b==4 else 0),.5),np.full(int(.5*R),900.)),.6)
for i in range(8): add(3.5+i*.125,hat(),.6)
add(4.5,kick(.5),1.2); add(4.5,clap(),.8)
for n in (0,7,12,15,19): add(4.5,pluck(st(n+24),.5)*1.0,.22)
x=np.tanh(L[:N]*1.15); x[-1500:]*=np.linspace(1,0,1500); x*=.89/abs(x).max()
dl=int(.011*R); r=np.concatenate([np.zeros(dl),x[:-dl]]); st2=np.stack([x*.88+r*.12,x*.88-r*.12+r*.06],1)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i','-','-c:a','aac','-b:a','96k','-f','adts',sys.argv[1]],input=st2.astype('<f4').tobytes(),check=True)
