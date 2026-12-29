import json,sys,subprocess,os,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,F=1080,1920,30
G='/usr/share/fonts/truetype/google-fonts/'
rot,out=sys.argv[1],sys.argv[2]; test=[float(x) for x in sys.argv[3:]]
C=json.load(open(rot))['cenas']; T=sum(c['t'] for c in C); N=round(T*F)
rng=np.random.default_rng(7)
def font(s,w):
    f=ImageFont.truetype(G+'Lora-Variable.ttf',s); f.set_variation_by_axes([w]); return f
def grad(stops):
    y=np.linspace(0,1,H); p=[s[0] for s in stops]
    a=np.stack([np.interp(y,p,[s[1][k] for s in stops]) for k in range(3)],-1)
    return np.repeat(a[:,None],W,1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); SX,SY=540,1480
def fin(a): return Image.fromarray(np.clip(a+rng.uniform(-1.2,1.2,(H,W,1)),0,255).astype('uint8'))
night=grad([(0,(8,12,34)),(.5,(20,26,62)),(.78,(52,44,88)),(1,(60,48,86))])
dawn=grad([(0,(24,30,74)),(.38,(70,48,100)),(.6,(158,80,92)),(.77,(246,164,92)),(1,(255,206,130))])
r=np.hypot(xx-SX,yy-SY); dawn+=np.exp(-(r/330)**2)[...,None]*np.array([90,90,80])
ang=np.arctan2(yy-SY,xx-SX); ray=(np.sin(ang*22)*.5+.5)**3*np.exp(-r/620)
dawn+=ray[...,None]*np.array([60,46,26])
st=np.zeros((H,W))
for _ in range(230):
    x,y=rng.integers(3,W-3),rng.integers(3,1250); b=rng.uniform(60,210)
    st[y,x]+=b; st[y-1:y+2,x-1:x+2]+=b*.4
night+=st[...,None]
night,dawn=fin(night),fin(dawn)
# colinas e cruz
S=2; hill=Image.new('RGBA',(W*S,H*S)); d=ImageDraw.Draw(hill); xs=np.arange(0,W+9,8)
def ridge(f,c): d.polygon([(int(x*S),int(f(x)*S)) for x in xs]+[(W*S,H*S),(0,H*S)],fill=c)
ridge(lambda x:1590+45*np.sin(x/190+1)+20*np.sin(x/80),(66,40,78,255))
top=lambda x:1560+((x-540)/540)**2*190+8*np.sin(x/60)
ridge(top,(26,18,42,255))
c=(26,18,42,255)
d.rectangle([(540-13)*S,1250*S,(540+13)*S,1580*S],fill=c); d.rectangle([(540-92)*S,1338*S,(540+92)*S,1364*S],fill=c)
hill=hill.resize((W,H),Image.LANCZOS)
g=np.exp(-(np.hypot(*np.mgrid[-24:25,-24:25])/8)**2)
dot=np.zeros((49,49,4),'uint8'); dot[...,:3]=(255,226,160); dot[...,3]=g*190; dot=Image.fromarray(dot)
dust=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(14,46),rng.uniform(0,6.3),rng.uniform(.35,1)) for _ in range(42)]
dots={}
def fade(im,a):
    if a>=.995: return im
    im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*a))); return im
def sprite(t,f,col,track=0):
    w=int(sum(f.getlength(q)+track for q in t)) if track else int(f.getlength(t)); a,b=f.getmetrics(); p=30
    s=Image.new('RGBA',(w+2*p,a+b+2*p)); dr=ImageDraw.Draw(s)
    def put(dd,c):
        if track:
            x=p
            for q in t: dd.text((x,p),q,font=f,fill=c); x+=f.getlength(q)+track
        else: dd.text((p,p),t,font=f,fill=c)
    put(dr,(10,8,30,235)); s=s.filter(ImageFilter.GaussianBlur(10)); put(ImageDraw.Draw(s),col); return s,p,w
def layout(c):
    f=font(c['tam'],600); sp=f.getlength(' '); L=[[]]; w=0
    for k in c['texto'].split():
        l=f.getlength(k)
        if w+l>850 and L[-1]: L.append([]); w=0
        L[-1].append((k,l)); w+=l+sp
    lh=int(c['tam']*1.34); y=690-lh*len(L)/2; I=[]
    if c['rotulo']:
        s,p,w=sprite(c['rotulo'],font(38,600),(255,206,120,255),5); I.append((s,540-w/2-p,y-95-p,0))
    n=0; dt=min(.13,(c['t']*.42)/len(c['texto'].split()))
    for l in L:
        x=540-(sum(k[1] for k in l)+sp*(len(l)-1))/2
        for k,wd in l:
            s,p,_=sprite(k,f,(255,206,120,255) if k.strip('.').isupper() and len(k)>2 else (255,248,232,255))
            I.append((s,x-p,y-p,.15+n*dt)); x+=wd+sp; n+=1
        y+=lh
    return I
LY=[layout(c) for c in C]
ez=lambda v:(lambda u:u*u*(3-2*u))(min(1,max(0,v)))
def frame(t):
    im=Image.blend(night,dawn,.12+.88*ez(t/(T*.85))).convert('RGBA')
    im.alpha_composite(hill)
    for x,y,v,ph,s in dust:
        yy=(y-v*t)%(H+50)-49; xx=x+18*np.sin(t*.6+ph); a=round((.35+.65*(.5+.5*np.sin(t*1.3+ph)))*s,1)
        if a not in dots: dots[a]=fade(dot,a)
        if 0<=xx<W-49 and 0<=yy<H-49: im.alpha_composite(dots[a],(int(xx),int(yy)))
    b=0
    for i,c in enumerate(C):
        if b<=t<b+c['t']:
            u=t-b; o=1 if i==len(C)-1 else 1-ez((u-c['t']+.4)/.38)
            for s,x,y,s0 in LY[i]:
                q=ez((u-s0)/.45)*o
                if i==0 : q=max(q,0)
                if q>.01: im.alpha_composite(fade(s,q),(int(x),int(y+(1-ez((u-s0)/.45))*22)))
        b+=c['t']
    return im.convert('RGB')
if test:
    s=Image.new('RGB',(360*len(test),640))
    for i,t in enumerate(test): s.paste(frame(t).resize((360,640)),(360*i,0))
    s.save(out); sys.exit()
# trilha original
R=44100; n=int(T*R); tt=np.arange(n)/R; A=np.zeros(n)
ch=[(146.8,220,293.7,370),(123.5,185,293.7,370),(98,196,246.9,293.7),(110,220,277.2,329.6)]
D=T/5
for i in range(5):
    e=np.clip((tt-i*D+1)/1.6,0,1)*np.clip(((i+1)*D+1-tt)/1.6,0,1)
    for f in (ch+ch[:1])[i]:
        for h,a in((1,1),(2,.28),(3,.1)): A+=e*a*(np.sin(2*np.pi*f*h*tt)+np.sin(2*np.pi*f*h*1.003*tt))*.05
b=0
for c in C:
    u=tt-b; m=u>=0
    for f,a in((587.3,.13),(880,.07),(1174.7,.04)): A[m]+=a*np.exp(-u[m]*1.5)*np.sin(2*np.pi*f*u[m])*np.clip(u[m]/.01,0,1)
    b+=c['t']
k=int(.35*R); w=A.copy()
for j,g0 in((1,.4),(2,.22),(3,.12)): w[k*j:]+=A[:-k*j]*g0
w*=np.clip(tt/.4,0,1)*np.clip((T-tt)/1.5,0,1); w=w/abs(w).max()*.6
with wave.open('trilha.wav','wb') as o: o.setparams((1,2,R,0,'NONE','')); o.writeframes((w*32767).astype('<i2').tobytes())
tmp=out[:-4]+'.tmp.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i','trilha.wav','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
for i in range(N): p.stdin.write(frame(i/F).tobytes())
p.stdin.close()
assert p.wait()==0; os.replace(tmp,out)
