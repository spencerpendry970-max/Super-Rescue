"""Practice clip: a neon dancer spinning two light toys on the 360 platform. Portrait 1080p60, stored sideways with a rotation flag like a real camera."""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
W,H,F,D=540,960,60,5.6
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-vf','scale=1080:1920','-c:v','libx264','-preset','veryfast','-crf','27','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
rng=np.random.default_rng(3); bk=[(rng.uniform(0,6.28),rng.uniform(80,620),rng.uniform(4,16),[(255,70,190),(70,220,255),(255,170,50),(150,80,255)][i%4]) for i in range(46)]
for i in range(int(F*D)):
    t=i/F; im=Image.new('RGB',(W,H),(16,12,38)); d=ImageDraw.Draw(im); a=t*1.35
    for ph,y,r,c in bk:                      # crowd lights sweep past as the arm orbits
        z=np.cos(ph+a)
        if z>0: x=W/2+np.sin(ph+a)*W*.95; k=.4+.6*z; d.ellipse([x-r*k,y-r*k,x+r*k,y+r*k],fill=tuple(int(v*k*.75) for v in c))
    im=im.filter(ImageFilter.GaussianBlur(5)); d=ImageDraw.Draw(im)
    d.ellipse([90,800,450,880],fill=(38,34,70),outline=(78,232,255),width=4)
    b=8*abs(np.sin(t*6.28)); cx=W/2+10*np.sin(t*3.1); skin=(214,150,110); sh=(cx,430-b)
    for s in (-1,1): d.line([(cx+s*12,610-b),(cx+s*34,720),(cx+s*30,835)],fill=(52,60,150),width=34,joint='curve')
    d.rounded_rectangle([cx-52,405-b,cx+52,625-b],24,fill=(236,64,150)); d.ellipse([cx-40,300-b,cx+40,392-b],fill=skin); d.pieslice([cx-46,288-b,cx+46,382-b],180,360,fill=(40,24,60)); d.rounded_rectangle([cx-32,336-b,cx+32,352-b],7,fill=(12,10,24)); d.arc([cx-16,352-b,cx+16,376-b],20,160,fill=(120,50,50),width=4)
    for s,c in ((-1,(255,92,200)),(1,(78,232,255))):
        th=s*t*9+(.8 if s>0 else 0); hx,hy=cx+s*120,470-b-40*np.sin(t*3)
        d.line([(cx+s*48,425-b),(cx+s*95,490-b),(hx,hy)],fill=skin,width=20,joint='curve')
        ox,oy=hx+105*np.cos(th),hy+105*np.sin(th); d.line([(hx,hy),(ox,oy)],fill=c,width=3)
        d.ellipse([ox-19,oy-19,ox+19,oy+19],fill=c); d.ellipse([ox-11,oy-11,ox+11,oy+11],fill=(255,255,255))
    p.stdin.write(im.tobytes())
p.stdin.close(); sys.exit(p.wait())
