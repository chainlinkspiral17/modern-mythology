"""The drafting sheet on Frasier's bench (dressing under the phone in close-ups): paper,
pencil, a river between two street grids. python tools/figure/bench_plan.py out.jpg"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H, S = 1536, 1024, 2
rng = np.random.default_rng(5)
def cloud(n, seed):
    r = np.random.default_rng(seed)
    return np.asarray(Image.fromarray((r.random((n, int(n*1.5)))*255).astype('uint8')).resize((W, H), Image.BICUBIC), float)/255-.5
paper = np.array([196, 170, 126], float)*(1+.16*cloud(5, 1)+.10*cloud(24, 2)+.05*cloud(170, 3)+.05*cloud(700, 4))[..., None]
yy, xx = np.mgrid[0:H, 0:W]
edge = np.minimum.reduce([xx, W-xx, yy, H-yy])/90.
paper *= (.72+.28*np.clip(edge+.5*cloud(14, 6), 0, 1))[..., None]
ink = Image.new('L', (W*S, H*S), 0); d = ImageDraw.Draw(ink)
def river(x): return H*(.52+.17*np.sin(x/W*5.2+.6)+.05*np.sin(x/W*13))
def wob(p, amt=1.2): return [((x+rng.normal(0, amt))*S, (y+rng.normal(0, amt))*S) for x, y in p]
def line(a, b, v=150, w=2, over=8):
    a, b = np.array(a, float), np.array(b, float); u = (b-a)/(np.hypot(*(b-a))+1e-6)
    a, b = a-u*over*rng.random(), b+u*over*rng.random(); n = max(3, int(np.hypot(*(b-a))/40))
    d.line(wob([a+(b-a)*t for t in np.linspace(0, 1, n)], .5), fill=int(v*rng.uniform(.75, 1.1)), width=w*S//2, joint='curve')
xs = np.arange(60, W-60, 12)
for k, v in ((-46, 235), (46, 235), (-30, 95), (28, 95), (-12, 60), (11, 60)):
    d.line(wob([(x, river(x)+k+3*np.sin(x/37+k)) for x in xs], .6), fill=v, width=(3 if abs(k) == 46 else 1)*S)
c, s = np.cos(-.13), np.sin(-.13)
def turn(p): return (W/2+(p[0]-W/2)*c-(p[1]-H/2)*s, H/2+(p[0]-W/2)*s+(p[1]-H/2)*c)
gx = np.cumsum(rng.uniform(62, 104, 22)); gy = np.cumsum(rng.uniform(46, 74, 20))
for i in range(len(gx)-1):
    for j in range(len(gy)-1):
        b = [turn(p) for p in ((gx[i]+7, gy[j]+7), (gx[i+1]-7, gy[j]+7), (gx[i+1]-7, gy[j+1]-7), (gx[i]+7, gy[j+1]-7))]
        if any(not (60 < x < W-60 and 55 < y < H-55) or abs(y-river(x)) < 62 for x, y in b): continue
        for q in range(4): line(b[q], b[(q+1) % 4], 175)
        t = rng.random()
        if t < .3:                                    # hatched: built
            for u in np.arange(.1, 1, .13): line(np.array(b[0])*(1-u)+np.array(b[1])*u, np.array(b[3])*(1-u)+np.array(b[2])*u, 80, 1, 2)
        elif t < .65:                                 # split into lots
            for u in (.33, .66): line(np.array(b[0])*(1-u)+np.array(b[1])*u, np.array(b[3])*(1-u)+np.array(b[2])*u, 110, 1, 2)
for bx in (430, 905, 1240):                           # bridges
    for o in (-6, 6): line((bx+o, river(bx)-58), (bx+o+8, river(bx)+58), 220, 3)
for r in (70, 74, 118): d.ellipse([(905-r)*S, (river(905)-r)*S, (905+r)*S, (river(905)+r)*S], outline=int(200 if r < 100 else 90), width=S)
line((905, river(905)), (1330, 150), 130)
for k in range(5):                                    # a note in the corner: strokes, not words
    x = 1240
    while x < 1240+rng.uniform(130, 210):
        n = rng.uniform(12, 34); line((x, 118+k*22), (x+n, 118+k*22+rng.normal(0, 2)), 170, 2, 2); x += n+9
ink = np.asarray(ink.resize((W, H), Image.LANCZOS), float)/255
ink *= np.clip(.95+.9*cloud(300, 9), .35, 1)
out = paper*(1-ink[..., None]*.80)+np.array([34, 30, 34])*ink[..., None]*.80
ring = Image.new('L', (W, H), 0); r = ImageDraw.Draw(ring)
r.ellipse([215, 640, 415, 840], outline=120, width=9); r.arc([245, 620, 445, 820], 20, 240, fill=70, width=6)
ring = np.asarray(ring.filter(ImageFilter.GaussianBlur(2)), float)[..., None]/255*np.clip(1+1.5*cloud(40, 8), 0, 1)[..., None]
out = out*(1-ring)+np.array([92, 58, 30])*ring
for fx in (W/2, ):                                    # a fold
    out *= (1-.16*np.exp(-((xx-fx-2)/3.)**2)+.10*np.exp(-((xx-fx+5)/4.)**2))[..., None]
Image.fromarray(np.clip(out, 0, 255).astype('uint8')).save(sys.argv[1], quality=88)
