import json,sys,subprocess,os,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,F=1080,1920,30
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fontes/')
rot,out=sys.argv[1],sys.argv[2]; test=[float(x) for x in sys.argv[3:]]
J=json.load(open(rot)); C=J['cenas']; CEN=J.get('cenario','aurora'); FIG=J.get('figura','cruz'); SEED=J.get('semente',7)
for c in C:
    c.setdefault('rotulo',''); q=len(c['texto'].split()); c.setdefault('t',round(max(1.9,.7+q*.25),1)); L=len(c['texto'].replace('*',''))
    c.setdefault('tam',132 if L<26 else 116 if L<45 else 98 if L<65 else 84 if L<90 else 74 if L<130 else 64)
T=sum(c['t'] for c in C); N=round(T*F)
rng=np.random.default_rng(SEED)
def font(s,w):
    f=ImageFont.truetype(G+'Lora-Variable.ttf',s); f.set_variation_by_axes([w]); return f
def grad(stops):
    y=np.linspace(0,1,H); p=[s[0] for s in stops]
    a=np.stack([np.interp(y,p,[s[1][k] for s in stops]) for k in range(3)],-1)
    return np.repeat(a[:,None],W,1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); SX,SY=540,1480
def fin(a): return Image.fromarray(np.clip(a+rng.uniform(-1.2,1.2,(H,W,1)),0,255).astype('uint8'))
PAL={ # ceu inicial, ceu final, brilho, raios, colina longe, colina perto
'aurora':([(0,(8,12,34)),(.5,(20,26,62)),(.78,(52,44,88)),(1,(60,48,86))],[(0,(24,30,74)),(.38,(70,48,100)),(.6,(158,80,92)),(.77,(246,164,92)),(1,(255,206,130))],(90,90,80),(60,46,26),(66,40,78),(26,18,42)),
'noite':([(0,(4,8,24)),(.5,(10,20,48)),(1,(24,40,74))],[(0,(6,12,36)),(.45,(18,36,80)),(.77,(52,92,140)),(1,(90,130,170))],(110,115,110),(24,34,46),(20,36,66),(8,14,32)),
'manha':([(0,(12,30,60)),(.5,(28,62,100)),(1,(70,104,130))],[(0,(20,58,104)),(.4,(44,100,146)),(.6,(110,160,180)),(.77,(250,216,160)),(1,(255,232,190))],(60,60,50),(44,40,26),(50,86,100),(18,42,54)),
'violeta':([(0,(18,8,34)),(.5,(42,20,68)),(1,(70,36,86))],[(0,(40,18,72)),(.4,(88,38,110)),(.62,(170,74,130)),(.77,(240,146,150)),(1,(255,196,176))],(80,80,80),(56,36,44),(78,34,84),(32,14,44)),
'esmeralda':([(0,(4,20,26)),(.5,(10,42,48)),(1,(26,66,66))],[(0,(8,40,50)),(.4,(18,78,82)),(.62,(90,136,104)),(.77,(238,200,110)),(1,(255,226,150))],(80,80,60),(50,46,20),(24,72,68),(8,30,34))}
P=PAL[CEN]; night=grad(P[0]); dawn=grad(P[1])
r=np.hypot(xx-SX,yy-SY); dawn+=np.exp(-(r/330)**2)[...,None]*np.array(P[2])
ang=np.arctan2(yy-SY,xx-SX); ray=(np.sin(ang*22)*.5+.5)**3*np.exp(-r/620)
dawn+=ray[...,None]*np.array(P[3])
st=np.zeros((H,W))
for _ in range(230):
    x,y=rng.integers(3,W-3),rng.integers(3,1250); b=rng.uniform(60,210)
    st[y,x]+=b; st[y-1:y+2,x-1:x+2]+=b*.4
night+=st[...,None]
night,dawn=fin(night),fin(dawn)
# colinas e cruz
S=2; hill=Image.new('RGBA',(W*S,H*S)); d=ImageDraw.Draw(hill); xs=np.arange(0,W+9,8)
def ridge(f,c): d.polygon([(int(x*S),int(f(x)*S)) for x in xs]+[(W*S,H*S),(0,H*S)],fill=c)
if FIG!='barco': ridge(lambda x:1590+45*np.sin(x/190+1)+20*np.sin(x/80),P[4]+(255,))
top=lambda x:1560+((x-540)/540)**2*190+8*np.sin(x/60)
c=P[5]+(255,)
if FIG!='barco': ridge(top,c)
def R_(x0,y0,x1,y1,k): d.rectangle([x0*S,y0*S,x1*S,y1*S],fill=k)
def P_(pts,k): d.polygon([(x*S,y*S) for x,y in pts],fill=k)
CH=[]
if FIG=='cruz': R_(527,1250,553,1580,c); R_(448,1338,632,1364,c)
elif FIG=='igreja':
    R_(500,1390,580,1590,c); P_([(488,1392),(592,1392),(540,1270)],c); R_(536,1205,544,1280,c); R_(518,1225,562,1233,c)
    R_(580,1470,740,1600,c); P_([(570,1472),(752,1472),(715,1415),(580,1415)],c)
    k=(255,214,130,255)
    for x,y in((540,1440),(620,1520),(662,1520),(704,1520)): R_(x-9,y,x+9,y+34,k); d.ellipse([(x-9)*S,(y-9)*S,(x+9)*S,(y+9)*S],fill=k)
elif FIG=='velas':
    for x,y in((400,1440),(540,1360),(680,1470)):
        R_(x-30,y,x+30,1720,(240,226,196,255)); R_(x+12,y,x+30,1720,(212,190,156,255)); R_(x-2,y-14,x+2,y,(60,40,30,255)); CH.append((x,y-12))
elif FIG=='caminho':
    # estrada que leva à luz e pessoa sentada à beira, de braço erguido; o braço e o pó se movem em frame()
    est=tuple(min(255,int(v*.35+q*.65)) for v,q in zip(P[5],(226,160,110)))
    q_=np.linspace(0,1,60); me=540-70*np.sin(q_*np.pi*1.5)*q_**.6; la=7+190*q_**1.7; ys_=1561+360*q_
    P_(list(zip(me-la,ys_))+list(zip(me+la,ys_))[::-1],est+(255,))
elif FIG not in('montanhas','barco','manto','arvore'): sys.exit('figura desconhecida')
hill=hill.resize((W,H),Image.LANCZOS)
# mar em camadas e barco (figura 'barco'), animados em frame()
def onda(k,cor):
    a=Image.new('RGBA',((W+480)*S,520*S)); e=ImageDraw.Draw(a); am,wl=8+7*k,(120,160,240)[k]
    pt=[(x*S,int((40+am*np.sin(2*np.pi*x/wl)+am*.35*np.sin(4*np.pi*x/wl+k))*S)) for x in range(0,W+489,8)]
    e.polygon(pt+[((W+480)*S,520*S),(0,520*S)],fill=cor+(255,)); e.line(pt,fill=tuple(min(255,v+46) for v in cor)+(255,),width=4*S)
    return a.resize((W+480,520),Image.LANCZOS)
if FIG=='barco':
    mix=lambda q:tuple(int(P[4][k]*(1-q)+P[5][k]*q) for k in range(3))
    MAR=[onda(k,mix(q)) for k,q in enumerate((0,.5,1))]
    BAR=Image.new('RGBA',(400*S,460*S)); e=ImageDraw.Draw(BAR); z=lambda *p:[(x*S,y*S) for x,y in p]
    e.polygon(z((192,30),(202,30),(202,350),(192,350)),fill=(40,26,24,255))
    e.polygon(z((206,50),(206,310),(330,310),(290,170)),fill=(244,230,200,255)); e.polygon(z((188,80),(188,310),(96,310)),fill=(222,202,168,255))
    e.polygon(z((40,335),(200,350),(365,325),(310,425),(95,425)),fill=(58,34,28,255)); e.line(z((40,335),(200,350),(365,325)),fill=(150,96,58,255),width=7*S)
    BAR=BAR.resize((400,460),Image.LANCZOS)
# manto de tecido com franja, balançando ao vento (figura 'manto')
MW,MH=760,640; my,mx=np.mgrid[0:MH,0:MW].astype(np.float32)
def manto(t):
    v=my/MH; off=26*v*np.sin(t*1.9-v*3.2)+10*v*np.sin(t*3.1-v*5)
    x=mx-off; esq=250-190*v**.8; dr_=640+40*v
    hem=560+14*np.sin(x/38+t*1.3)+8*np.sin(x/17-t)
    u=(x-esq)/(dr_-esq); dob=.5+.5*np.sin(u*23+1.2*np.sin(v*4+t*.8)); dob=dob*.75+.25*(.5+.5*np.sin(u*51+v*3))
    L=.38+.62*dob; L=L*(1.05-.35*np.clip(u,0,1))
    base=np.array((236,220,190),'f4'); som=np.array((104,74,84),'f4')
    a=som+(base-som)*L[...,None]
    fx=(my>hem-58)&(my<hem-34); a[fx]=a[fx]*.35+np.array((214,150,60),'f4')*.65
    al=np.clip((x-esq)/2,0,1)*np.clip((dr_-x)/2,0,1)*np.clip((hem-my)/2,0,1)*np.clip(my/170,0,1)
    fr=(my>=hem-2)&(my<hem+44)&((x%17)<7)&(x>esq+4)&(x<dr_-6); a[fr]=(226,168,84); al=np.where(fr,1,al)
    return Image.fromarray(np.dstack([np.clip(a,0,255),al*255]).astype('uint8'))
# árvore com pessoa sentada no galho, copa e folhas ao vento (figura 'arvore')
if FIG=='arvore':
    TR=Image.new('RGBA',(W*S,H*S)); e=ImageDraw.Draw(TR); k_=P[5]+(255,)
    def galho(pts,w0,w1):
        n_=len(pts)-1
        for j in range(n_*24):
            u=j/24; i_=int(u); q_=u-i_; x=pts[i_][0]*(1-q_)+pts[i_+1][0]*q_; y=pts[i_][1]*(1-q_)+pts[i_+1][1]*q_; r_=(w0+(w1-w0)*u/n_)/2
            e.ellipse([(x-r_)*S,(y-r_)*S,(x+r_)*S,(y+r_)*S],fill=k_)
    galho([(770,1640),(762,1500),(775,1380),(765,1200)],92,54); galho([(765,1440),(640,1405),(500,1398),(330,1372)],44,16)
    galho([(772,1330),(860,1240),(930,1170)],40,18); galho([(768,1300),(690,1210),(620,1160)],36,16)
    # pessoa no galho: cabeça, tronco, braço apontando para a luz, pernas pendentes
    e.ellipse([(472-23)*S,(1262-23)*S,(472+23)*S,(1262+23)*S],fill=k_)
    e.polygon([(x*S,y*S) for x,y in((455,1288),(492,1288),(520,1392),(450,1392))],fill=k_)
    galho([(466,1302),(425,1332),(392,1372)],15,11); galho([(470,1388),(432,1394),(424,1452)],24,14); galho([(500,1390),(462,1398),(456,1462)],24,14)
    TR=TR.resize((W,H),Image.LANCZOS)
    rl=np.random.default_rng(SEED+5); COP=[]
    for j,(cx,cy,rx,ry,q_) in enumerate(((800,1130,250,110,.30),(640,1120,190,90,.22),(950,1180,170,110,.15),(800,1140,230,95,0),(610,1150,150,70,0),(960,1210,140,85,0))):
        a=Image.new('RGBA',(620,360)); d2=ImageDraw.Draw(a); cor=tuple(int(P[5][z]*(1-q_)+P[4][z]*q_*1.5) for z in range(3))+(255,)
        for _ in range(260):
            an,rr=rl.uniform(0,6.283),rl.uniform(0,1)**.5; x,y=310+rx*rr*np.cos(an),180+ry*rr*np.sin(an); w_=rl.uniform(12,30)
            d2.ellipse([x-w_,y-w_*.7,x+w_,y+w_*.7],fill=cor)
        COP.append((a,cx-310,cy-180,j))
    FOL=[(rl.uniform(640,1050),rl.uniform(0,1),rl.uniform(70,130),rl.uniform(0,6.3)) for _ in range(9)]
if FIG=='caminho':
    # silhueta com o manto sobre a cabeça; desenhada em coordenadas próprias (420x480)
    PES=Image.new('RGBA',(420*S,480*S)); e=ImageDraw.Draw(PES); z=lambda *p:[(x*S,y*S) for x,y in p]; k_=tuple(int(v*.55) for v in P[5])+(255,)
    e.polygon(z((232,128),(262,150),(286,210),(318,300),(346,400),(352,452),(60,452),(54,424),(96,396),(128,344),(168,330),(178,250),(190,180),(206,140)),fill=k_)
    e.ellipse([172*S,62*S,246*S,146*S],fill=k_); e.polygon(z((200,64),(236,70),(262,110),(276,190),(222,180)),fill=k_)
    e.ellipse([92*S,322*S,184*S,420*S],fill=k_); e.ellipse([44*S,418*S,112*S,456*S],fill=k_)
    PES=PES.resize((420,480),Image.LANCZOS)
    BRA=Image.new('RGBA',(420*S,480*S)); e=ImageDraw.Draw(BRA)
    for (x0,y0),(x1,y1),w0,w1 in(((206,196),(140,150),34,26),((140,150),(92,66),26,16),((92,66),(80,40),20,13)):
        for j in range(60):
            q=j/59; x=x0+(x1-x0)*q; y=y0+(y1-y0)*q; r_=(w0+(w1-w0)*q)/2; e.ellipse([(x-r_)*S,(y-r_)*S,(x+r_)*S,(y+r_)*S],fill=k_)
    BRA=BRA.resize((420,480),Image.LANCZOS)
if J.get('impacto'):
    cl=np.zeros((1600,W,4),'uint8'); cl[...,:3]=(255,214,140); cl[...,3]=np.exp(-(np.hypot(xx[:1600]-540,yy[:1600]-800)/300)**2)*230; CLARAO=Image.fromarray(cl)
g=np.exp(-(np.hypot(*np.mgrid[-24:25,-24:25])/8)**2)
dot=np.zeros((49,49,4),'uint8'); dot[...,:3]=(255,226,160); dot[...,3]=g*190; dot=Image.fromarray(dot)
m=np.mgrid[-150:151,-150:151]; q=np.hypot(m[0],m[1])
halo=np.zeros((301,301,4),'uint8'); halo[...,:3]=(255,190,90); halo[...,3]=np.exp(-(q/58)**2)*150; halo=Image.fromarray(halo)
fl=Image.new('RGBA',(80,160)); fd=ImageDraw.Draw(fl)
fd.polygon([(40,8),(58,70),(62,104),(52,134),(40,142),(28,134),(18,104),(22,70)],fill=(255,170,60,255)); fd.ellipse([29,84,51,136],fill=(255,244,200,255))
fl=fl.filter(ImageFilter.GaussianBlur(3)).resize((44,88))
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
def layout(c,gancho=False):
    f=font(c['tam'],600); sp=f.getlength(' '); L=[[]]; w=0
    for k in c['texto'].split():
        l=f.getlength(k.replace('*',''))
        if w+l>850 and L[-1]: L.append([]); w=0
        L[-1].append((k,l)); w+=l+sp
    lh=int(c['tam']*1.34); y=690-lh*len(L)/2; I=[]
    if c['rotulo']:
        s,p,w=sprite(c['rotulo'],font(38,600),(255,206,120,255),5); I.append((s,540-w/2-p,y-95-p,-9 if gancho else 0))
    n=0; dt=min(.09,(c['t']*.3)/len(c['texto'].split()))
    for l in L:
        x=540-(sum(k[1] for k in l)+sp*(len(l)-1))/2
        for k,wd in l:
            o='*' in k; k=k.replace('*','')
            s,p,_=sprite(k,f,(255,206,120,255) if o or (k.strip('.,!?').isupper() and len(k)>2) else (255,248,232,255))
            I.append((s,x-p,y-p,-9 if gancho else .02+n*dt)); x+=wd+sp; n+=1
        y+=lh
    return I
LY=[layout(c,i==0) for i,c in enumerate(C)]
ez=lambda v:(lambda u:u*u*(3-2*u))(min(1,max(0,v)))
def frame(t):
    im=Image.blend(night,dawn,J.get('luz',.5)+(1-J.get('luz',.5))*ez(t/(T*.8))).convert('RGBA')
    im.alpha_composite(hill)
    if FIG=='barco':
        for k,(y0,v,wl) in enumerate(((1460,26,120),(1520,-44,160),(1610,70,240))):
            if k==1:
                bb=BAR.rotate(5*np.sin(t*1.7),resample=Image.BICUBIC,center=(200,380)); im.alpha_composite(bb,(330,int(1125+12*np.sin(t*2.1))))
            m_=MAR[k]; x0=int((v*t)%wl); y=int(y0-40+5*np.sin(t*1.5+k)); im.alpha_composite(m_.crop((x0,0,x0+W,min(520,H-y))),(0,y))
    if FIG=='arvore':
        for a,x,y,j in COP[:3]: im.alpha_composite(a.crop((0,0,min(620,W-int(x+9*np.sin(t*1.8+j))),360)),(int(x+9*np.sin(t*1.8+j)),int(y+4*np.sin(t*2.3+j))))
        im.alpha_composite(TR)
        for a,x,y,j in COP[3:]: im.alpha_composite(a.crop((0,0,min(620,W-int(x+14*np.sin(t*2.1+j))),360)),(int(x+14*np.sin(t*2.1+j)),int(y+5*np.sin(t*2.6+j))))
        dd=ImageDraw.Draw(im)
        for x,f0,v,ph in FOL:
            c_=(f0*420+v*t)%420; y=1230+c_; x=x-.2*c_+22*np.sin(t*2.2+ph); w_=9+4*np.sin(t*4+ph)
            dd.ellipse([x-w_,y-5,x+w_,y+5],fill=P[5]+(255,))
    if FIG=='caminho':
        im.alpha_composite(BRA.rotate(7*np.sin(t*2.6),resample=Image.BICUBIC,center=(206,196)),(640,1240)); im.alpha_composite(PES,(640,1240))
    if FIG=='manto':
        im.alpha_composite(manto(t),(300,985)); im.alpha_composite(fade(halo,.75+.25*np.sin(t*2.4)),(int(395+30*np.sin(t*1.9-3)),1400))
    for i,(x,y) in enumerate(CH):
        o=.8+.12*np.sin(t*7+i*2)+.08*np.sin(t*13+i); im.alpha_composite(fade(halo,o),(x-150,y-190))
        h=int(80+8*np.sin(t*6+i*2)); im.alpha_composite(fl.resize((44,h)),(x-22,y-h+4))
    for x,y,v,ph,s in dust:
        yy=(y-v*t)%(H+50)-49; xx=x+18*np.sin(t*.6+ph); a=round((.35+.65*(.5+.5*np.sin(t*1.3+ph)))*s,1)
        if a not in dots: dots[a]=fade(dot,a)
        if 0<=xx<W-49 and 0<=yy<H-49: im.alpha_composite(dots[a],(int(xx),int(yy)))
    # impacto: a câmera se afasta da luz e o gancho assenta no lugar no 1º segundo
    if J.get('impacto') and t<1.2:
        v=(1-min(1,t/1.2))**3; z=1+.5*v; cx,cy=540,1480; w_,h_=W/z,H/z; x0=cx-cx/z; y0=cy-cy/z
        o=.9*v; gl=fade(CLARAO,o) if o>.01 else None
        if gl: im.alpha_composite(gl,(0,SY-800),(0,0,W,min(1600,H-SY+800)))
        im=im.resize((W,H),Image.BILINEAR,box=(x0,y0,x0+w_,y0+h_))
    b=0
    for i,c in enumerate(C):
        if b<=t<b+c['t']:
            u=t-b; o=1 if i==len(C)-1 else 1-ez((u-c['t']+.2)/.18)
            for s,x,y,s0 in LY[i]:
                q=ez((u-s0)/.25)*o
                if i==0 : q=max(q,0)
                if i==0 and J.get('impacto') and u<.7:
                    k=1+.13*(1-u/.7)**3*np.cos(u*9); s2=s.resize((int(s.width*k),int(s.height*k)),Image.BILINEAR)
                    im.alpha_composite(fade(s2,q),(max(0,int(540+(x-540)*k)),int(690+(y-690)*k))); continue
                if q>.01: im.alpha_composite(fade(s,q),(int(x),int(y+(1-ez((u-s0)/.25))*22)))
        b+=c['t']
    return im.convert('RGB')
if test:
    s=Image.new('RGB',(360*len(test),640))
    for i,t in enumerate(test): s.paste(frame(t).resize((360,640)),(360*i,0))
    s.save(out); sys.exit()
# trilha original
R=44100; n=int(T*R); tt=np.arange(n)/R; A=np.zeros(n)
kk=2**((SEED%5-2)/12)
ch=[(146.8,220,293.7,370),(123.5,185,293.7,370),(98,196,246.9,293.7),(110,220,277.2,329.6)]
D=T/5
for i in range(5):
    e=np.clip((tt-i*D+1)/1.6,0,1)*np.clip(((i+1)*D+1-tt)/1.6,0,1)
    for f in (ch+ch[:1])[i]:
        f*=kk
        for h,a in((1,1),(2,.28),(3,.1)): A+=e*a*(np.sin(2*np.pi*f*h*tt)+np.sin(2*np.pi*f*h*1.003*tt))*.05
b=0
for c in C:
    u=tt-b; m=u>=0
    for f,a in((587.3*kk,.13),(880*kk,.07),(1174.7*kk,.04)): A[m]+=a*np.exp(-u[m]*1.5)*np.sin(2*np.pi*f*u[m])*np.clip(u[m]/.01,0,1)
    b+=c['t']
k=int(.35*R); w=A.copy()
for j,g0 in((1,.4),(2,.22),(3,.12)): w[k*j:]+=A[:-k*j]*g0
w*=np.clip(tt/.4,0,1)*np.clip((T-tt)/1.5,0,1); w=w/abs(w).max()*.6
with wave.open('trilha.wav','wb') as o: o.setparams((1,2,R,0,'NONE','')); o.writeframes((w*32767).astype('<i2').tobytes())
tmp=out[:-4]+'.tmp.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i','trilha.wav','-c:v','libx264','-crf','22','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
for i in range(N): p.stdin.write(frame(i/F).tobytes())
p.stdin.close()
assert p.wait()==0; os.replace(tmp,out)
