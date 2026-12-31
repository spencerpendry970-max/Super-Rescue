"""Original 5.0 s backing track, shaped to match timeline.js: soft swell in, open slow section, gentle lift, resolved ending.
Usage: make_beat.py out.aac (needs numpy + ffmpeg)"""
import sys, subprocess, numpy as np
R=44100; N=int(5.0*R); rng=np.random.default_rng(3); L=np.zeros((N+3*R,2))
def T(d): return np.arange(int(d*R))/R
def add(t,s,g=1.,pan=0.):
    i=int(t*R); s=s[:len(L)-i]; L[i:i+len(s),0]+=s*g*(1-pan)**.5; L[i:i+len(s),1]+=s*g*(1+pan)**.5
def f(n): return 55*2**(n/12)
def air(x,fc):                      # smooth low pass in the frequency domain
    X=np.fft.rfft(x); w=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(X/(1+(w/fc)**4),len(x))
def pad(notes,d,a,r,g,bright):      # warm chord: a few slightly detuned soft saws per note, spread left to right
    t=T(d); e=np.minimum(1,t/a)*np.minimum(1,(d-t)/r); e=e*e*(3-2*e)
    for j,n in enumerate(notes):
        for pan,det in ((-.6,-.0022),(.6,.0025),(0,0)):
            p=f(n)*(1+det)*t+rng.random(); s=sum(np.sin(2*np.pi*k*p)/k**1.5 for k in range(1,7)); add(pad.at,air(s,bright)*e,.42*g/len(notes),pan)
def kick(g,t0): t=T(.42); add(t0,np.sin(2*np.pi*(46*t+62*(1-np.exp(-t*30))/30))*np.exp(-t*8.5)*np.minimum(1,t*900),g)
def bell(n,t0,g,pan):               # soft plucked key with two quiet echoes
    t=T(1.3); s=(np.sin(2*np.pi*f(n)*t)+.22*np.sin(4*np.pi*f(n)*t)*np.exp(-t*6))*np.exp(-t*4)*np.minimum(1,t*250)
    for k,q in ((0,1),(.375,.35),(.75,.14)): add(t0+k,s,g*q,pan*(1 if k!=.375 else -1))
def shaker(t0,g): t=T(.07); x=rng.normal(size=len(t)); add(t0,(x-air(x,6500))*np.exp(-t*60)*np.minimum(1,t*400),g,.25)
# chords: A minor 9 > F major 9 > C add 9 (home)
pad.at=0;    pad((12,19,24,26,31),1.45,.55,.35,.55,900)
pad.at=1.25; pad((8,20,24,27,31),1.95,.25,.4,.75,1500)
pad.at=3.0;  pad((12,19,24,26,31),1.45,.2,.35,.62,1800)
pad.at=4.25; pad((15,22,27,29,31),1.1,.12,.7,.8,1400)
t=T(1.25); x=rng.normal(size=len(t)); add(0,air(x,1800)*(t/1.25)**2.5*np.minimum(1,(1.25-t)*25),.5)          # breath into the slow section
t=T(.5); x=rng.normal(size=len(t)); add(2.5,air(x,2600)*(t/.5)**2*np.minimum(1,(.5-t)*25),.4)
for t0,n,d in ((1.25,-4,1.7),(3.0,0,1.2),(4.25,3,.75)): t=T(d); add(t0,np.sin(2*np.pi*f(n)*t)*np.minimum(1,t*60)*np.minimum(1,(d-t)*8)*np.exp(-t*.7),.42)
for t0,g in ((1.25,.85),(3.0,.8),(3.5,.7),(4.0,.7),(4.25,.0)): kick(g,t0) if g else None
for i in range(5): shaker(3.0+i*.25+.125,.10)
for t0,n,p in ((.25,36,-.3),(.75,43,.3),(1.25,44,0),(1.75,39,-.35),(2.25,43,.35),(2.75,36,0),(3.0,43,.2),(3.5,48,-.3),(4.25,46,0),(4.25,39,.25)): bell(n,t0,.17,p)
y=L[:N].copy()
rv=np.zeros_like(y)                  # small, soft room
for c in (0,1): t=T(1.2); h=rng.normal(size=len(t))*np.exp(-t*5.5); h=air(h,3200); h/=np.sqrt((h**2).sum()); m=N+len(h); rv[:,c]=np.fft.irfft(np.fft.rfft(y[:,c],m)*np.fft.rfft(h,m),m)[:N]
y=np.tanh((y+.18*rv)*.8); y[:300]*=np.linspace(0,1,300)[:,None]; e=int(.35*R); y[-e:]*=np.cos(np.linspace(0,np.pi/2,e))[:,None]; y*=.72/abs(y).max()
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i','-','-c:a','aac','-b:a','112k','-f','adts',sys.argv[1]],input=y.astype('<f4').tobytes(),check=True)
