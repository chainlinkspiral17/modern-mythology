#!/usr/bin/env python3
"""city_sounds.py: what the two painted openings sound like (draft 1, 2026-12-25).

Andy: "an ambient city life track." Every sound here is worked out from
arithmetic, nothing is recorded and nothing is downloaded, so the repo keeps this
page and each machine makes the sounds once (packs/city_sounds.json, run by
build_packs.py). The one thing it listens to is the game's own bar tune, heard
through the riverboat's wall.

  city_night   72 s loop   far traffic, tyres on wet streets, the bridge's joints, once a siren, a horn, a buoy's bell
  city_rain    32 s loop   small rain on a parking lot: asphalt, puddles, boards, a tin lamp
  city_inside  a loop      the bar through the hull: the tune, talk without words, glasses, steps
  city_drip    21 s loop   a downpipe, and the drip off a lamp
  city_train   34 s        a freight over the river: its horn, and the rails
  city_barge   15 s        a barge's horn and what the banks give back
  city_creak   7.5 s       old timber and iron on slow water

  python3 city_sounds.py --out assets/3d/splats [--only city_rain] [--tune FILE.wav]
leaves NAME.sound.bin: plain wave files under a name that git leaves alone."""
import argparse, os, sys, wave
import numpy as np
from scipy import signal as sg
SR = 48000; KEPT = 32000                                # worked out at 48 000 a second, kept at 32 000: nothing in them is higher


def load(path):
    """a wave file as two rows of numbers at SR"""
    with wave.open(path) as w: n, c, r, x = w.getsampwidth(), w.getnchannels(), w.getframerate(), w.readframes(w.getnframes())
    if n != 2: raise SystemExit('%s: only 16-bit sounds are read here' % path)
    x = np.frombuffer(x, '<i2').reshape(-1, c).astype(np.float64) / 32768; g = np.gcd(SR, r); x = sg.resample_poly(x, SR // g, r // g, axis=0) if r != SR else x
    return x if c == 2 else np.repeat(x[:, :1], 2, 1)


def save(name, a, q=0):
    """only the tallest drops are rounded off; a loop still meets itself"""
    L = 10 ** (-3.5 / 20); k = .55 * L; b = abs(a); a = np.where(b > k, np.sign(a) * (k + (L - k) * np.tanh((b - k) / (L - k))), a); m = int(round(len(a) * KEPT / SR)); a = np.clip(sg.resample(a, m, axis=0), -1, 1)
    with wave.open(os.path.join(OUT, name + '.sound.bin'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(KEPT); w.writeframes((a * 32767).round().astype('<i2').tobytes())
    print('%s: %.1f s, loudness %.1f dB, highest %.1f dB' % (name, m / KEPT, 20 * np.log10(np.sqrt((a ** 2).mean())), 20 * np.log10(abs(a).max())), flush=True)


def H(n): return np.fft.rfftfreq(n,1/SR)
def cf(x,fn):                                  # filter round the loop (or the padded shot)
    X=np.fft.rfft(x,axis=0); g=fn(H(len(x))); return np.fft.irfft(X*(g[:,None] if x.ndim>1 else g),len(x),axis=0)
def noise(n,fn,r):
    f=H(n); g=fn(f); X=g*np.exp(2j*np.pi*r.random(len(f))); X[0]=0; x=np.fft.irfft(X,n); return x/np.sqrt((x**2).mean())
def lp(fc,o=2): return lambda f: 1/np.sqrt(1+(f/fc)**(2*o))
def hp(fc,o=2): return lambda f: (f/fc)**o/np.sqrt(1+(f/fc)**(2*o))
def bump(fc,w): return lambda f: np.exp(-(np.log(np.maximum(f,1e-3)/fc)/w)**2)
def mul(*a): 
    def g(f):
        y=np.ones_like(f)
        for q in a: y=y*q(f)
        return y
    return g
def slow(n,per,r,lo=0.,hi=1.):                 # a slow wandering 0..1 that meets itself
    f=H(n); k=(f>0)&(f<1/per); X=np.zeros(len(f),complex); X[k]=np.exp(2j*np.pi*r.random(k.sum()))*r.random(k.sum()); x=np.fft.irfft(X,n); x=(x-x.min())/(x.max()-x.min()); return lo+(hi-lo)*x
def cadd(b,x,t):
    i=int(t*SR)%len(b); m=len(x)
    if m>len(b): raise ValueError
    e=min(m,len(b)-i); b[i:i+e]+=x[:e]
    if e<m: b[:m-e]+=x[e:]
def add(b,x,t):
    i=int(t*SR); e=min(len(x),len(b)-i)
    if e>0: b[i:i+e]+=x[:e]
def pan(x,p,itd=True):                         # p -1..1, a little time between the ears
    a=(p+1)*np.pi/4; y=np.stack([x*np.cos(a),x*np.sin(a)],1)
    if itd and abs(p)>.05:
        d=int(abs(p)*0.0006*SR); s=0 if p>0 else 1; y[:,s]=np.concatenate([np.zeros(d),y[:len(y)-d,s]])
    return y
def tail(sec,r,rt=(3.0,1.0),taps=(),fc=2500,pre=.02):   # an open-air echo: a few banks answering, then a wash
    n=int(sec*SR); t=np.arange(n)/SR; o=np.zeros((n,2))
    for c in range(2):
        w=r.standard_normal(n); lo=cf(w,lp(450,2))*10**(-3*t/rt[0]); hi=cf(w,mul(hp(450,2),lp(fc,1)))*10**(-3*t/rt[1]); y=(lo*1.6+hi)*np.clip((t-pre)/.12,0,1); o[:,c]=y/np.sqrt((y**2).sum())
    for d,g,p in taps:
        k=int((.04+.16*min(d,3.))*SR); b=r.standard_normal(k)*np.exp(-np.arange(k)/k*4)*np.clip(np.arange(k)/(k*.12),0,1); b=cf(b,lp(fc*.6,1)); b/=np.sqrt((b**2).sum()); add(o,pan(b*g,p),d)
    return o
def conv(x,ir,circ=False):
    n=len(x)+(0 if circ else len(ir)); N=n; 
    if circ and len(ir)>N: ir=ir[:N]
    if x.ndim==1: x=np.stack([x,x],1)
    X=np.fft.rfft(x,N,axis=0); I=np.fft.rfft(ir,N,axis=0); return np.fft.irfft(X*I,N,axis=0)
def norm(x,rms): return x*10**(rms/20)/np.sqrt((x**2).mean())
def turn(a,span=1.2):                           # start the loop where it is quietest near its start
    n=len(a); W=int(.03*SR); m=a.mean(1); d=np.concatenate([m,m])[None][0]; h=np.abs(np.diff(d,append=0)); best=(9,0)
    for s in range(-int(span*SR),int(span*SR),240):
        i=(s-W)%n; v=np.sqrt((h[i:i+2*W]**2).mean())+3*abs(d[s%n]-0)*0+abs(a[s%n]).max()*.05
        if v<best[0]: best=(v,s)
    return np.roll(a,-best[1],axis=0)


def night():
    r=np.random.default_rng(7); T=72; n=T*SR; t=np.arange(n)/SR; mix=np.zeros((n,2))
    # far traffic: three bands that swell on their own
    for fn,per,lv in ((mul(bump(75,.5),hp(35,2)),11,-41),(bump(190,.6),7,-40),(mul(bump(520,.55),lp(1200,2)),5,-45)):
        c=noise(n,fn,r); l,q=noise(n,fn,r),noise(n,fn,r); e=slow(n,per,r,.25,1.)**1.3; w=np.stack([c*.75+l*.65,c*.75+q*.65],1)*e[:,None]; mix+=norm(w,lv)
    # the works over the water: a steady 60-cycle breath, nearly nothing
    hum=sum(g*np.sin(2*np.pi*round(f*T)/T*t+p) for f,g,p in ((60,1,.3),(120,.6,1.),(119.5,.4,2.),(180,.2,.5),(240.5,.12,1.4))); mix+=norm(np.stack([hum*slow(n,9,r,.5,1.),hum*slow(n,9,r,.5,1.)],1),-51)
    # cars on the wet street behind the lot, each its own distance, speed and side
    wet=np.zeros((n,2)); passes=[]
    def car(at,d,v,side,kind,g):
        L=min(26.,2*14*d/ v+6); m=int(L*SR); u=np.arange(m)/SR-L/2; x=v*u*side; R=np.sqrt(d*d+x*x); a=(d/R)**2.1; a*=np.clip((L/2-abs(u))/2.5,0,1)**2
        bright=np.clip(d/R,0,1)
        hi=noise(m,mul(bump(2100,.75),lp(4200,2)),r)*a*bright; md=noise(m,mul(bump(780,.7),lp(2000,2)),r)*a; lo=noise(m,bump(130,.5),r)*a
        dop=1+ (-v*side*x/R*side)/343.; ph=2*np.pi*np.cumsum((46 if kind=='car' else 31)*dop)/SR*1.; eng=sum(np.sin(k*ph+k)/k**1.1 for k in range(1,9))*a
        k={'car':(.55,.75,.35,.10),'truck':(.45,.9,1.2,.35)}[kind]; y=(hi*k[0]+md*k[1]+lo*k[2]+eng*k[3])*g
        p=np.clip(x/R*.85,-.9,.9); an=(p+1)*np.pi/4; return np.stack([y*np.cos(an),y*np.sin(an)],1),at-L/2
    plan=[(4.5,26,11,1,'car',1.),(11.8,34,12,-1,'car',.7),(19.0,24,10,-1,'car',1.05),(21.6,30,11,-1,'car',.75),(30.5,38,9,1,'truck',.95),(38.2,28,12,1,'car',.8),(46.5,25,10.5,-1,'car',1.),(54.0,33,12,1,'car',.65),(57.2,24,9.5,1,'car',.95),(66.0,36,11,-1,'car',.7)]
    for p in plan: y,s=car(*p); cadd(wet,y,s%T)
    ir=tail(1.6,r,(1.4,.6),((.09,.25,-.6),(.17,.2,.5)),3000); wet=wet*.8+conv(wet,ir,True)*.35; wet=cf(wet,lp(3600,1)); mix+=wet*10**(-35/20)
    # tyres over the bridge's joints, far off: two soft knocks
    kn=np.zeros((n,2))
    for s in (8.6,15.3,24.9,27.4,35.7,43.2,51.0,61.8,69.4):
        for d in (0,.24+.03*r.random()):
            m=int(.35*SR); u=np.arange(m)/SR; b=sum(np.exp(-u*q)*np.sin(2*np.pi*f*u+r.random()*6) for f,q in ((63,16),(104,20),(171,28)))*np.clip(u/.012,0,1); cadd(kn,pan(b*(.5+.5*r.random()),.35+.15*r.random()),s+d)
    river=tail(4.5,r,(3.6,1.4),((.42,.5,.6),(.95,.35,-.5),(1.6,.2,.3)),1500); mix+=norm(cf(kn*.5+conv(kn,river,True)*.8,lp(400,2)),-46)
    # once, a siren going away on the far side; a horn tapped twice; a bell on the channel buoy
    far=np.zeros((n,2)); m=int(11*SR); u=np.arange(m)/SR; f=690+ (0.5-.5*np.cos(2*np.pi*u/4.4))**.8*560; f*=1-.012*u/11; ph=2*np.pi*np.cumsum(f)/SR; y=(np.sin(ph)+.35*np.sin(2*ph+.4)+.12*np.sin(3*ph))*np.sin(np.pi*np.clip(u/11,0,1))**1.4*(.7+.3*np.sin(2*np.pi*.31*u)); q=np.linspace(-.25,-.65,m); a=(q+1)*np.pi/4; cadd(far,np.stack([y*np.cos(a),y*np.sin(a)],1)*.12,40.5)
    for s,l in ((26.3,.16),(26.62,.34)):
        m=int(l*SR); u=np.arange(m)/SR; y=sum(np.sin(2*np.pi*k*f*u)/k for f in (415,502) for k in (1,2,3,4))*np.clip(np.minimum(u/.015,(l-u)/.04),0,1); cadd(far,pan(y*.10,-.5),s)
    for s0 in (13.4,33.1,62.6):
        s=s0
        for k in range(int(r.integers(2,4))):
            m=int(3.2*SR); u=np.arange(m)/SR; g=.35+.65*r.random(); y=sum(w*np.exp(-u*q)*np.sin(2*np.pi*512*x*u+x) for x,w,q in ((.5,.4,.9),(1,.9,1.4),(1.19,.6,1.8),(1.5,.35,2.2),(2.01,.5,2.8),(2.74,.2,4)))*np.clip(u/.006,0,1); cadd(far,pan(y*g*.10,.55),s); s+=1.15+.9*r.random()
    far=cf(far,mul(lp(1000,2),hp(150,2))); far=far*.35+conv(far,river,True)*.9; mix+=norm(far,-49)
    mix=cf(mix,mul(hp(32,2),lp(9000,1)))
    save('city_night',turn(mix)*10**(12/20),4)


def rain():
    r=np.random.default_rng(11); T=32; n=T*SR; mix=np.zeros((n,2))
    def place(b,x,p,at):
        a=(p+1)*np.pi/4; y=np.stack([x*np.cos(a),x*np.sin(a)],1); cadd(b,y,at)
    # far-off wash, breathing in slow gusts
    w=np.zeros((n,2)); g=slow(n,4,r,.55,1.)
    for c in range(2): w[:,c]=noise(n,mul(bump(2600,1.0),lp(7000,1),hp(350,2)),r)*g
    w=norm(w,-41); mix+=w
    # small drops on asphalt: thousands of short dry ticks, near ones brighter
    patter=np.zeros((n,2)); bank=[]
    for k in range(60):
        m=int(r.uniform(.0025,.009)*SR); u=np.arange(m)/m; fc=r.uniform(1500,6500); x=noise(512,bump(fc,.45),r)[:m]*np.exp(-u*r.uniform(3,6)); bank.append(x*np.clip(u*12,0,1))
    for i in range(T*330): place(patter,bank[r.integers(60)]*np.exp(r.normal(-1.6,.85)),r.uniform(-.95,.95),r.uniform(0,T))
    patter=norm(patter,-34); mix+=patter
    # drops in puddles: the bubble each one shuts in, its note rising as it closes
    def plip(f0,q,rise,g):
        m=int(min(.16,7/q)*SR); u=np.arange(m)/SR; f=f0*(1+rise*u*q); return g*np.exp(-u*q)*np.sin(2*np.pi*np.cumsum(f)/SR)*np.clip(u/.0006,0,1)
    pud=np.zeros((n,2)); near=np.zeros((n,2)); drops=0
    for i in range(T*26):
        f=np.exp(r.normal(np.log(2300),.42)); place(pud,plip(f,r.uniform(45,140),r.uniform(.0,.22),np.exp(r.normal(-1.2,.7))),r.uniform(-.9,.9),r.uniform(0,T))
    for i in range(int(T*2.3)):
        f=np.exp(r.normal(np.log(1250),.38)); s=(i+r.uniform(0,.9))/2.3; p=r.uniform(-.8,.8); x=plip(f,r.uniform(28,60),r.uniform(.05,.35),1.); k=bank[r.integers(60)]*.9; x[:len(k)]+=k; place(near,x*np.exp(r.normal(-.35,.45)),p,s); drops+=1
        if r.random()<.45: place(near,plip(f*r.uniform(1.2,1.8),80,.2,.35),p,s+r.uniform(.03,.09))
    pud=norm(pud,-35); near=norm(near,-33); mix+=pud; mix+=near
    # on the boards, and on the tin of the lamp and the deck's roof
    def modes(fs,qs,gs,L):
        m=int(L*SR); u=np.arange(m)/SR; return sum(g*np.exp(-u*q)*np.sin(2*np.pi*f*u) for f,q,g in zip(fs,qs,gs))*np.clip(u/.0008,0,1)
    wood=np.zeros((n,2)); tin=np.zeros((n,2))
    WB=[modes(np.array([1,2.31,3.9])*np.exp(r.uniform(np.log(170),np.log(760))),(75,120,190),(1,.5,.25),.07) for k in range(24)]; TB=[modes(np.array([1,1.53,2.17,2.9,4.1])*r.uniform(780,1500),np.array([38,50,65,80,110])*r.uniform(.8,1.5),(.5,1,.7,.6,.4),.13) for k in range(16)]
    for i in range(T*34): place(wood,WB[r.integers(24)]*np.exp(r.normal(-1.2,.8)),r.uniform(-.9,.5),r.uniform(0,T))
    for i in range(T*8): place(tin,TB[r.integers(16)]*np.exp(r.normal(-1.3,.8)),r.uniform(.15,.75),r.uniform(0,T))
    wood=norm(wood,-39); tin=norm(tin,-44); mix+=wood; mix+=tin
    ir=tail(.7,r,(.5,.4),((.021,.3,-.7),(.034,.25,.7)),5000,.004); mix=mix*.92+conv(mix,ir,True)*.16; mix=cf(mix,mul(hp(110,2),lp(11000,1)))
    save('city_rain',turn(mix)*10**(7/20),4)


def inside():
    r=np.random.default_rng(31)
    m0=load(TUNE).mean(1); n=len(m0); T=n/SR; t=np.arange(n)/SR
    f=int(.02*SR); m0=m0.copy(); m0[:f]*=np.linspace(0,1,f); m0[-f:]*=np.linspace(1,0,f)     # its own ends meet in quiet, then the room carries over them
    def ring(x,F,Q,G):
        y=0
        for a,q,g in zip(F,Q,G): w=2*np.pi*a/SR; R=np.exp(-np.pi*a/q/SR); y=y+g*sg.lfilter([(1-R)],[1,-2*R*np.cos(w),R*R],x)
        return y
    V=[(300,870,2240),(530,1840,2480),(660,1720,2410),(730,1090,2440),(570,840,2410),(440,1020,2240),(490,1350,1690),(390,1990,2550)]
    def talk(f0,sz,busy,q):                        # somebody at a table: syllables with a tune to them and no words in them
        b=np.zeros(n); s=q.uniform(0,3)
        while s<T-1:
            L=int(q.integers(4,15)); top=f0*q.uniform(.95,1.2); g=q.uniform(.5,1.)*(1.5 if q.random()<.1 else 1)
            for k in range(L):
                d=q.uniform(.11,.25); m=int((d+.05)*SR); p=top*(1-.22*k/L)*np.exp(q.normal(0,.05)); ph=np.cumsum(np.linspace(p,p*q.uniform(.9,1.06),m))/SR; pul=np.diff(np.floor(ph),prepend=0.)+.02*q.standard_normal(m)
                v=V[q.integers(8)]; y=ring(sg.lfilter([1],[1,-.96],pul),[a*sz for a in v],(6,9,10),(1,.6,.3))*np.interp(np.arange(m)/m,[0,.18,.7,1],[0,1,.75,0]); cadd(b,y*g*q.uniform(.6,1.),s); s+=d*q.uniform(.85,1.05)
            s+=q.exponential(1/busy)+.25
        return b
    crowd=np.zeros((n,2))
    for i in range(11):
        q=np.random.default_rng(100+i); low=i%2==0; v=talk(q.uniform(92,128) if low else q.uniform(165,225),1. if low else 1.14,q.uniform(.45,1.),q); crowd+=pan(v/np.sqrt((v**2).mean())*q.uniform(.45,1.),q.uniform(-.8,.8),False)
    glass=np.zeros((n,2))
    for i in range(int(T*1.1)):
        q=.5+r.random(); f=r.uniform(1500,3400) if r.random()<.45 else r.uniform(700,1300); m=int(.22*SR); u=np.arange(m)/SR; y=sum(g*np.exp(-u*k)*np.sin(2*np.pi*f*x*u+x) for x,g,k in ((1,1,22),(2.32,.5,34),(3.9,.25,50)))*np.clip(u/.001,0,1); cadd(glass,pan(y*q,r.uniform(-.8,.8),False),r.uniform(0,T))
    room=tail(1.4,r,(1.0,.75),((.013,.5,-.5),(.029,.4,.6),(.047,.3,-.2)),4200,.002)
    rm=lambda x,k: (lambda w: x*np.sqrt((w**2).mean()/(x**2).mean())*(1-k)+w*k)(conv(x,room,True))
    mus=rm(np.stack([m0,m0],1),.6); crd=rm(crowd,.75); gls=rm(glass,.7)
    wall=lambda f: (1/np.sqrt(1+(f/330)**5)+.10/np.sqrt(1+(f/1500)**4))*(1+.7*bump(165,.12)(f)+.5*bump(285,.1)(f)-.35*bump(230,.09)(f))   # planks, and a little by the glass
    mix=norm(cf(mus,mul(wall,hp(120,2))),-27)*slow(n,8,r,.8,1.)[:,None]+norm(cf(crd,mul(wall,hp(140,2),lambda f:(np.maximum(f,1)/300)**.35)),-29.5)+norm(cf(gls,mul(wall,hp(400,1))),-47)
    feet=np.zeros(n); s=1.3
    while s<T-1.5:                                  # someone crossing the floor inside
        if r.random()<.35:
            for k in range(int(r.integers(4,8))): m=int(.16*SR); u=np.arange(m)/SR; cadd(feet,np.exp(-u*34)*np.sin(2*np.pi*r.uniform(78,96)*u)*np.clip(u/.006,0,1)*r.uniform(.6,1.),s+k*.56+r.normal(0,.02))
            s+=4
        s+=r.uniform(2,6)
    mix+=norm(pan(feet,-.15),-43); W=.75; M,S=(mix[:,0]+mix[:,1])/2,(mix[:,0]-mix[:,1])/2*W; mix=np.stack([M+S,M-S],1)
    save('city_inside',mix*10**(5/20),3)


def drip():
    r=np.random.default_rng(32)
    def ring(x,F,Q,G):
        y=0
        for a,q,g in zip(F,Q,G): w=2*np.pi*a/SR; R=np.exp(-np.pi*a/q/SR); y=y+g*sg.lfilter([(1-R)],[1,-2*R*np.cos(w),R*R],x)
        return y
    # ---- a downpipe and the drip off the lamp
    T=21; n=T*SR; mix=np.zeros((n,2))
    def plip(f0,q,rise): m=int(min(.2,7/q)*SR); u=np.arange(m)/SR; f=f0*(1+rise*u*q); return np.exp(-u*q)*np.sin(2*np.pi*np.cumsum(f)/SR)*np.clip(u/.0007,0,1)
    trick=np.zeros((n,2)); e=slow(n,2.2,r,.25,1.)
    for i in range(T*70): s=r.uniform(0,T); cadd(trick,pan(plip(np.exp(r.normal(np.log(1150),.38)),r.uniform(60,150),r.uniform(0,.25))*np.exp(r.normal(-1,.6))*e[int(s*SR)%n],-.35+r.normal(0,.08),False),s)
    pipe=sum(g*0 for g in (0,)); pu=np.zeros(n)
    for i in range(T*16): pu[r.integers(n)]+=np.exp(r.normal(-1,.7))
    x=np.concatenate([pu,pu]); x=ring(x,(238,476,722,965),(26,24,20,16),(1,.6,.4,.2))[n:]; hollow=pan(x,-.35,False)
    drip=np.zeros((n,2))
    for N,p,f,g in ((28,.45,930,1.),(17,-.6,1420,.6)):   # two drips, neither quite steady
        for k in range(N):
            s=(k+r.normal(0,.05))*T/N; q=g*np.exp(r.normal(0,.22)); cadd(drip,pan(plip(f*np.exp(r.normal(0,.05)),24,.16)*q,p,False),s)
            c=noise(int(.012*SR),bump(3200,.5),r)*np.exp(-np.arange(int(.012*SR))/70.); cadd(drip,pan(c*.22*q,p,False),s-.004 if s>.004 else s)
            if r.random()<.6: cadd(drip,pan(plip(f*r.uniform(1.4,1.9),46,.2)*q*.4,p,False),s+r.uniform(.05,.11))
    mix=norm(trick,-34)+norm(hollow,-38)+norm(drip,-31); ir=tail(.9,r,(.7,.5),((.016,.4,.6),(.031,.3,-.6)),4500,.003); mix=mix*.85+conv(mix,ir,True)*.3; mix=cf(mix,mul(hp(120,2),lp(9000,1)))
    save('city_drip',turn(mix)*10**(7/20),4)


def train():
    r=np.random.default_rng(23)
    # ---- the freight over the river
    n=34*SR; dry=np.zeros(n)
    def bell(f,L,k):                              # one horn bell: a reed's many harmonics through its flare
        m=int((L+.5)*SR); u=np.arange(m)/SR; on=.05+.05*r.random(); env=np.clip(u/ (on+.09),0,1)**1.3*np.where(u>L,np.exp(-(u-L)*13),1); f=f*(1-.030*np.exp(-u/(.10+.05*r.random()))-.012*np.clip((u-L)/.3,0,1))*(1+.0012*np.sin(2*np.pi*(4.1+k*.37)*u+k)); ph=2*np.pi*np.cumsum(f)/SR; q=0
        for h in range(1,15): fr=f.mean()*h; q=q+np.sin(h*ph+h*h*.7+k)*(1/h**.55)*np.exp(-(np.log(fr/900)/1.15)**2)*np.clip(env*(1.6)-.04*h,0,1)
        return q*env
    def blast(at,L,g=1.):
        for k,(f,w) in enumerate(((311.1,1),(370.0,.9),(415.3,.85),(493.9,.8),(622.3,.7))): add(dry,bell(f*(1+r.normal(0,.0018)),L,k)*w*g,at+.02*k*r.random())
    for a,L,g in ((.4,3.0,.85),(4.7,3.1,.95),(8.9,.9,.9),(10.9,4.6,1.)): blast(a,L,g)
    echo=tail(5.5,r,(3.6,1.3),((.55,.55,.55),(1.05,.34,-.65),(1.7,.18,.2),(2.5,.08,-.3)),1100,.05)
    horn=conv(dry,echo)[:n]*1.0+pan(dry,.25)*.045*np.sqrt((conv(dry,echo)**2).mean()/(dry**2).mean())*10; horn=cf(horn,mul(lp(850,2),hp(200,1))); horn=norm(horn,-24)
    t=np.arange(n)/SR; swell=np.clip(t/9,0,1)**1.5*np.clip((n/SR-t)/9,0,1)**1.4
    rum=norm(noise(n,mul(bump(62,.55),hp(32,2)),r)*(1+.35*np.sin(2*np.pi*13.2*t+1.5*np.sin(2*np.pi*.17*t)))*swell,-39)
    steel=norm(noise(n,bump(210,.45),r)*swell*slow(n,1.2,r,.5,1.),-42)
    cl=np.zeros(n); s=6.0; per=1.34
    while s<31.:                                  # two trucks to a joint: da-dum .. da-dum
        for d,g in ((0,1),(.155,.85),(.47,.95),(.625,.8)):
            m=int(.5*SR); u=np.arange(m)/SR; x=sum(w*np.exp(-u*q)*np.sin(2*np.pi*f*u+r.random()*6) for f,w,q in ((88,1,13),(143,.8,16),(212,.7,18),(334,.45,22),(521,.25,30)))*np.clip(u/.007,0,1); add(cl,x*g*(.7+.6*r.random()),s+d+r.normal(0,.008))
        s+=per
    cl=cl*swell; river=tail(3.2,r,(2.6,1.),((.35,.5,.5),(.8,.3,-.5)),1200); clat=norm(cf(conv(cl,river)[:n]*.8+pan(cl,.3)*.35*np.sqrt((conv(cl,river)**2).mean()/(cl**2).mean()),lp(520,2)),-39)
    tr=horn+clat+np.stack([rum+steel*.6,rum+steel],1); tr=cf(np.vstack([tr,np.zeros((SR,2))]),hp(38,2))[:n]; tr*=np.clip(t/.05,0,1)[:,None]*np.clip((n/SR-t)/2.5,0,1)[:,None]**1.5
    wid=lambda a,k:np.stack([(a[:,0]+a[:,1])/2+k*(a[:,0]-a[:,1])/2,(a[:,0]+a[:,1])/2-k*(a[:,0]-a[:,1])/2],1)
    save('city_train',wid(tr,.7)*10**(7/20),3)


def barge():
    r=np.random.default_rng(24)
    wid=lambda a,k:np.stack([(a[:,0]+a[:,1])/2+k*(a[:,0]-a[:,1])/2,(a[:,0]+a[:,1])/2-k*(a[:,0]-a[:,1])/2],1)
    # ---- the barge
    n=15*SR; t=np.arange(n)/SR; dry=np.zeros(n)
    for k,(f,w,d) in enumerate(((104.,1.,0),(130.6,.8,.03),(155.9,.45,.05))):
        L=4.3; m=int((L+.9)*SR); u=np.arange(m)/SR; env=np.clip(u/.38,0,1)**1.4*np.where(u>L,np.exp(-(u-L)*6.5),1); q=f*(1-.035*np.exp(-u/.22)-.02*np.clip((u-L)/.6,0,1))*(1+.0016*np.sin(2*np.pi*3.3*u+k)); ph=2*np.pi*np.cumsum(q)/SR
        add(dry,w*env*sum(np.sin(h*ph+h*1.3+k)/h**.75*np.exp(-(np.log(f*h/330)/1.0)**2) for h in range(1,13)),.15+d)
    dry+=.05*noise(n,bump(700,.6),r)*np.interp(t,[0,.2,.6,4.4,5,15],[0,1,.5,.5,0,0])
    echo=tail(7,r,(4.2,1.6),((.7,.55,.6),(1.4,.34,-.7),(2.2,.18,.35),(3.1,.08,-.2)),900,.06); w=conv(dry,echo)[:n]; b=w+pan(dry,-.2)*np.sqrt((w**2).mean()/(dry**2).mean())*.75; b=cf(np.vstack([b,np.zeros((SR,2))]),mul(lp(620,2),hp(60,2)))[:n]; b*=np.clip((n/SR-t)/2.,0,1)[:,None]**1.5
    save('city_barge',norm(wid(b,.5),-21),3)


def creak():
    r=np.random.default_rng(25)
    # ---- old timber and iron on slow water
    n=int(7.5*SR); t=np.arange(n)/SR; body=np.zeros(n)
    def groan(at,L,lo,hi,g,seed):
        q=np.random.default_rng(seed); s=0; 
        while s<L:                                # it sticks, and lets go, and sticks
            x=s/L; rate=lo+(hi-lo)*np.sin(np.pi*x)**1.5*(1+.15*np.sin(9*x)); a=g*np.sin(np.pi*x)**.8*np.exp(q.normal(0,.22)); i=int((at+s)*SR); m=int(.0016*SR); body[i:i+m]+=a*np.hanning(m)*(1 if q.random()<.85 else -.6); s+=(1/rate)*np.exp(q.normal(0,.07))
    groan(.35,2.1,17,58,1.,3); groan(2.9,.55,30,74,.5,4); groan(3.9,2.5,13,41,.9,5)
    def ring(x,F,Q,G):
        y=0
        for f,q,g in zip(F,Q,G):
            w=2*np.pi*f/SR; R=np.exp(-np.pi*f/q/SR); y=y+g*sg.lfilter([np.sin(w)*R],[1,-2*R*np.cos(w),R*R],x)
        return y
    wood=ring(body,(186,342,517,790,1210,1880,2650),(9,13,16,18,20,18,14),(.4,.9,1.3,1.5,1.3,1.0,.5)); iron=ring(body,(131,311,587,934,1420),(30,55,70,80,80),(.5,.35,.22,.12,.06))
    slosh=noise(n,bump(420,.8),r)*np.interp(t,[0,.8,1.9,3.2,4.4,5.6,7.5],[0,.7,.25,.9,.3,.8,0])**1.5
    ch=np.zeros(n)
    for a in (2.72,2.80,2.93,6.35,6.41): m=int(.35*SR); u=np.arange(m)/SR; add(ch,(.5+.5*r.random())*sum(g*np.exp(-u*q)*np.sin(2*np.pi*f*u+f) for f,q,g in ((1130,14,.6),(1870,20,1),(2960,28,.7),(4310,40,.4))),a)
    x=norm(wood,-24)+norm(iron,-30); x=pan(x,.2)+pan(norm(slosh,-40),-.3)+pan(norm(ch,-47),.5); room=tail(1.6,r,(1.1,.6),((.05,.4,-.6),(.12,.3,.6),(.42,.2,.5)),2600,.005); y=conv(x,room)[:n]; y=x*.8+y*.35; y=cf(np.vstack([y,np.zeros((SR,2))]),mul(hp(135,2),lp(5600,1)))[:n]*np.clip((n/SR-t)/.9,0,1)[:,None]*np.clip(t/.05,0,1)[:,None]
    save('city_creak',y*10**(3/20),4)


ALL = {'city_night': night, 'city_rain': rain, 'city_inside': inside, 'city_drip': drip, 'city_train': train, 'city_barge': barge, 'city_creak': creak}

def make(name): ALL[name]()


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--only', default=''); ap.add_argument('--tune', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/audio/bgm/vol5_where_the_bar_used_to_be.wav')); a = ap.parse_args(); OUT = a.out; TUNE = a.tune; os.makedirs(OUT, exist_ok=True)
    import multiprocessing as mp
    todo = a.only.split(',') if a.only else ['city_night', 'city_inside', 'city_train', 'city_rain', 'city_drip', 'city_barge', 'city_creak']
    with mp.get_context('fork').Pool(min(4, os.cpu_count() or 1)) as pool: pool.map(make, todo, 1)
